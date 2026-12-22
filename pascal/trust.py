"""Local ECDSA identities. Only public certificates cross the network."""

import base64
import ctypes
import hashlib
import ipaddress
import os
import re
import secrets
import ssl
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

from . import permissions, store

PEM = ser.Encoding.PEM


def guard(condition, msg="Invalid machine request."):
    if not condition:
        raise PermissionError(msg)


def ident(value):
    guard(isinstance(value, str) and re.fullmatch("[a-f0-9]{32}", value))
    return value


def host(value):
    guard(
        isinstance(value, str)
        and re.fullmatch(r"[a-zA-Z0-9.-]{1,200}", value)
        and ".." not in value,
        "Choose an IPv4 address or DNS hostname.",
    )
    return value


def sha(data):
    return hashlib.sha256(data).hexdigest()


def public(key):
    return sha(
        key.public_bytes(ser.Encoding.DER, ser.PublicFormat.SubjectPublicKeyInfo)
    )


def fingerprint(cert):
    return cert.fingerprint(hashes.SHA256()).hex()


def load(pem):
    return x509.load_pem_x509_certificate(pem.encode("ascii"))


def _protect(data, encrypt):
    """Per-user Windows DPAPI, never the machine-wide option."""
    if os.name != "nt":
        return data

    class Blob(ctypes.Structure):
        _fields_ = [("size", ctypes.c_uint32), ("data", ctypes.c_void_p)]

    buf = ctypes.create_string_buffer(data)
    source = Blob(len(data), ctypes.addressof(buf))
    out = Blob()
    fn = (
        ctypes.windll.crypt32.CryptProtectData
        if encrypt
        else ctypes.windll.crypt32.CryptUnprotectData
    )
    if not fn(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(out)):
        raise PermissionError("Cannot open the machine key for this Windows user.")
    try:
        return ctypes.string_at(out.data, out.size)
    finally:
        ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(out.data))


def folder():
    root = store.data_dir() / "machine-keys"
    root.mkdir(mode=0o700, exist_ok=True, parents=True)
    from .projects import _link

    guard(
        not _link(root) and (os.name == "nt" or root.stat().st_mode & 0o077 == 0),
        "Unsafe machine key directory.",
    )
    return root


def _write(path, data):
    with os.fdopen(
        os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb"
    ) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def newkey():
    kid = uuid4().hex
    key = ec.generate_private_key(ec.SECP256R1())
    password = secrets.token_urlsafe(32).encode()
    _write(folder() / (kid + ".lock"), _protect(password, True))
    _write(
        folder() / (kid + ".key"),
        key.private_bytes(
            PEM, ser.PrivateFormat.PKCS8, ser.BestAvailableEncryption(password)
        ),
    )
    return kid, key


def paths(kid):
    key = folder() / (ident(kid) + ".key")
    lock = key.with_suffix(".lock")
    guard(
        all(
            not p.is_symlink() and (os.name == "nt" or p.stat().st_mode & 0o077 == 0)
            for p in (lock, key)
        )
    )
    return key, _protect(lock.read_bytes(), False)


def secret(kid):
    key, password = paths(kid)
    return ser.load_pem_private_key(key.read_bytes(), password)


def chain(ctx, kid, leaf):
    key, password = paths(kid)
    path = key.with_suffix(".pem")
    if not path.exists():
        _write(path, leaf.encode())
    guard(path.read_bytes() == leaf.encode(), "Certificate file mismatch.")
    ctx.load_cert_chain(path, key, password)


def name(subject):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, subject)])


def csr(key, install):
    return (
        x509.CertificateSigningRequestBuilder()
        .subject_name(name(ident(install)))
        .sign(key, hashes.SHA256())
        .public_bytes(PEM)
        .decode()
    )


def validate(csr_text, install):
    guard(isinstance(csr_text, str) and len(csr_text) < 4096)
    r = x509.load_pem_x509_csr(csr_text.encode("ascii"))
    key = r.public_key()
    guard(
        isinstance(key, ec.EllipticCurvePublicKey)
        and isinstance(key.curve, ec.SECP256R1)
        and r.is_signature_valid
        and r.subject == name(ident(install))
    )
    return key


def issue(ca_key, issuer, subject, key, kind, days):
    now = datetime.now(timezone.utc)
    root = kind == "ca"
    b = (
        x509.CertificateBuilder()
        .issuer_name(issuer)
        .subject_name(name(subject))
        .public_key(key)
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=2))
        .not_valid_after(now + timedelta(days=days))
        .add_extension(
            x509.BasicConstraints(ca=root, path_length=0 if root else None), True
        )
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(key), False)
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()),
            False,
        )
        .add_extension(
            x509.KeyUsage(True, False, False, False, False, root, root, False, False),
            True,
        )
    )
    if not root:
        server = kind == "server"
        b = b.add_extension(
            x509.ExtendedKeyUsage(
                [
                    ExtendedKeyUsageOID.SERVER_AUTH
                    if server
                    else ExtendedKeyUsageOID.CLIENT_AUTH
                ]
            ),
            False,
        )
        if server:
            try:
                san = x509.IPAddress(ipaddress.ip_address(subject))
            except ValueError:
                san = x509.DNSName(host(subject))
            b = b.add_extension(x509.SubjectAlternativeName([san]), False)
    return b.sign(ca_key, hashes.SHA256())


def pem(cert):
    return cert.public_bytes(PEM).decode()


def controller(c, hostname, port):
    owner = permissions.local_identity()
    row = c.execute("SELECT * FROM rm_controller WHERE owner=?", (owner,)).fetchone()
    if row:
        ca = load(row["ca"])
        ca_id = row["identity"]
        guard(
            ca.not_valid_after_utc > datetime.now(timezone.utc) + timedelta(days=91),
            "Controller authority requires replacement.",
        )
        if (
            row["host"] == hostname
            and row["expires"] > datetime.now(timezone.utc).timestamp() + 86400
        ):
            c.execute("UPDATE rm_controller SET port=? WHERE owner=?", (port, owner))
            return {**dict(row), "port": port}
        signer = secret(ca_id)
    else:
        ca_id, signer = newkey()
        ca = issue(signer, name(ca_id), ca_id, signer.public_key(), "ca", 3650)
    kid, key = newkey()
    leaf = issue(signer, ca.subject, host(hostname), key.public_key(), "server", 365)
    c.execute(
        """INSERT INTO rm_controller VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(owner) DO UPDATE SET
        host=excluded.host,port=excluded.port,leaf=excluded.leaf,expires=excluded.expires,server_key=excluded.server_key""",
        (
            owner,
            ca_id,
            hostname,
            port,
            pem(ca),
            pem(leaf),
            leaf.not_valid_after_utc.timestamp(),
            kid,
        ),
    )
    return dict(
        c.execute("SELECT * FROM rm_controller WHERE owner=?", (owner,)).fetchone()
    )


def server(cfg):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.verify_mode = ssl.CERT_OPTIONAL
    ctx.load_verify_locations(cadata=cfg["ca"])
    chain(ctx, cfg["server_key"], cfg["leaf"])
    return ctx


def client(cfg):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_verify_locations(cadata=cfg["ca"])
    if cfg.get("certificate"):
        chain(ctx, cfg["key"], cfg["certificate"])
    return ctx


def sign(key, message):
    return base64.b64encode(
        key.sign(permissions._canonical(message), ec.ECDSA(hashes.SHA256()))
    ).decode()


def verify(cert, message, signature):
    cert.public_key().verify(
        base64.b64decode(signature, validate=True),
        permissions._canonical(message),
        ec.ECDSA(hashes.SHA256()),
    )
