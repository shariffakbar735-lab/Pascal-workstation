"""Local cryptographic inspections. User input and derived material stay in live results."""

import base64
import binascii
import hmac
import json
import re
import time
from datetime import datetime, timezone

from cryptography import x509
from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa

from . import netprobe, toolkit

ACTIONS = [
    "SHA-256",
    "SHA-512",
    "HMAC generate",
    "HMAC verify",
    "Secure random",
    "Base64 encode",
    "Base64 decode",
    "Inspect public key",
    "Inspect certificate",
    "Verify RS256",
    "Verify Ed25519",
    "Review algorithm",
]
ALGORITHMS = [
    "SHA-256",
    "SHA-512",
    "SHA-1",
    "MD5",
    "DES",
    "ECB",
    "RC4",
    "AES-GCM",
    "RSA-1024",
]


def public(text):
    data = text.strip().encode()
    if len(data) > 16384 or b"PRIVATE KEY" in data:
        raise ValueError("Supply only a public PEM key or SSH public key.")
    if data.startswith(b"ssh-"):
        return serialization.load_ssh_public_key(data), "OpenSSH"
    return serialization.load_pem_public_key(data), "PEM"


def verify(key, algorithm, signature, data):
    try:
        if (
            algorithm == "RS256"
            and isinstance(key, rsa.RSAPublicKey)
            and 2048 <= key.key_size <= 8192
        ):
            key.verify(signature, data, padding.PKCS1v15(), hashes.SHA256())
        elif algorithm == "EdDSA" and isinstance(key, ed25519.Ed25519PublicKey):
            key.verify(signature, data)
        else:
            raise ValueError(
                "Expected a matching RSA (2048–8192 bit) or Ed25519 public key."
            )
    except InvalidSignature:
        return False
    return True


def crypto(find, live, action, text, key, public_key, expected, length, algorithm):
    if "PRIVATE KEY" in text + key + public_key:
        raise ValueError("Private keys are not accepted.")
    info = {
        "action": action,
        "limitation": "Transient output. A matching checksum alone does not authenticate the source.",
    }
    try:
        if action.startswith("SHA-"):
            live["hex"] = toolkit.hash_text(action.lower().replace("-", ""), text)
        elif action.startswith("HMAC"):
            if not key:
                raise ValueError()
            digest = toolkit.hmac_sign("sha256", key, text)
            if action == "HMAC verify":
                if not re.fullmatch("[0-9a-fA-F]{64}", expected):
                    raise ValueError()
                info["matches"] = hmac.compare_digest(digest, expected.lower())
            else:
                live["HMAC-SHA256"] = digest
        elif action == "Secure random":
            live["hex"] = toolkit.random_value(length)
        elif action == "Base64 encode":
            live["encoded"] = base64.b64encode(text.encode()).decode()
        elif action == "Base64 decode":
            output = base64.b64decode(text.strip(), validate=True).decode()
            if "PRIVATE KEY" in output:
                raise ValueError()
            live["UTF-8"] = output
        elif action == "Review algorithm":
            info["algorithm"] = algorithm
            if algorithm in {"MD5", "SHA-1", "DES", "ECB", "RC4", "RSA-1024"}:
                find(
                    "legacy",
                    "Legacy or unsuitable protection",
                    "Medium",
                    algorithm,
                    "Review the use case. Prefer SHA-256 or better for digests, authenticated encryption for confidentiality and current supported keys. Plan data migration before retirement.",
                )
        else:
            if action == "Inspect certificate":
                cert = x509.load_pem_x509_certificate(public_key.strip().encode())
                live["certificate"] = netprobe.cert_info(
                    cert.public_bytes(serialization.Encoding.DER)
                )
                k, fmt = cert.public_key(), "PEM X.509"
                now = datetime.now(timezone.utc)
                info["limitation"] = (
                    "Leaf inspection only. Trust chain, hostname and revocation are not checked."
                )
                if not cert.not_valid_before_utc <= now <= cert.not_valid_after_utc:
                    find(
                        "validity",
                        "Outside certificate validity period",
                        "High",
                        "System clock vs certificate validity",
                        "Check the clock and replace or renew the certificate.",
                    )
                if getattr(cert.signature_hash_algorithm, "name", None) in {
                    "sha1",
                    "md5",
                }:
                    find(
                        "weak-signature",
                        "Legacy certificate signature",
                        "Medium",
                        "Weak signing digest",
                        "Request a replacement certificate.",
                    )
            else:
                k, fmt = public(public_key)
            info.update(
                format=fmt,
                key_type=type(k).__name__.lstrip("_"),
                bits=getattr(k, "key_size", None),
            )
            if isinstance(k, rsa.RSAPublicKey) and k.key_size < 2048:
                find(
                    "short-rsa",
                    "Short RSA key",
                    "Medium",
                    str(k.key_size) + " bits",
                    "Rotate to a supported modern key and verify dependencies.",
                )
            if action.startswith("Verify"):
                info["verified"] = verify(
                    k,
                    "RS256" if action == "Verify RS256" else "EdDSA",
                    base64.b64decode(expected, validate=True),
                    text.encode(),
                )
                info["limitation"] = (
                    "Verifies these UTF-8 bytes against this public key. Verify key ownership separately."
                )
        if info.get("verified") is False or info.get("matches") is False:
            find(
                "mismatch",
                "Verification mismatch",
                "High",
                action,
                "Do not rely on this content. Check input encoding and trusted key independently.",
            )
    except (ValueError, UnsupportedAlgorithm, TypeError, binascii.Error, OverflowError):
        raise ValueError(
            "Invalid input for this operation. Check the format, key type, length and encoding."
        ) from None
    return info


def decode(part):
    if not re.fullmatch(r"[A-Za-z0-9_-]*", part):
        raise ValueError()
    raw = base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))
    if base64.urlsafe_b64encode(raw).decode().rstrip("=") != part:
        raise ValueError()
    return raw


def unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError()
    return obj


def jwt(find, live, token, mode, public_key):
    try:
        a, b, s = token.strip().split(".")
        h, p = [
            json.loads(decode(v).decode("utf8"), object_pairs_hook=unique)
            for v in (a, b)
        ]
        if (
            not isinstance(h, dict)
            or not isinstance(p, dict)
            or "crit" in h
            or "b64" in h
        ):
            raise ValueError()
        sig = decode(s)
        alg = h.get("alg")
        if not isinstance(alg, str):
            raise ValueError()
        result = {
            "algorithm": alg
            if alg in {"RS256", "EdDSA", "ES256", "HS256", "PS256", "none"}
            else "Other",
            "signature_verified": None,
            "limitation": "Never grant access from this result. Pin a trusted key and allowed algorithm, validate issuer, audience, time and application policy. Claims are untrusted.",
        }
        if (
            "iss" in p
            and not isinstance(p["iss"], str)
            or "aud" in p
            and not (
                isinstance(p["aud"], str)
                or isinstance(p["aud"], list)
                and all(isinstance(v, str) for v in p["aud"])
            )
        ):
            raise ValueError()
        live["header"] = {
            k: h[k][:120] for k in ("alg", "typ") if isinstance(h.get(k), str)
        }
        live["claims"] = {
            k: p[k]
            for k in ("iss", "aud", "exp", "iat", "nbf")
            if isinstance(p.get(k), (str, int, float, list))
        }
        live["other_claims_present"] = [
            k for k in ("sub", "jti", "azp", "scope", "nonce") if k in p
        ]
        if alg.lower() == "none" or not sig:
            find(
                "unsigned",
                "Missing signature or unsigned algorithm",
                "High",
                "No usable signed assertion",
                "Reject unsigned assertions and pin the allowed algorithm.",
            )
        if mode != "Decode only":
            if mode != alg:
                result["signature_verified"] = False
            else:
                result["signature_verified"] = verify(
                    public(public_key)[0], mode, sig, (a + "." + b).encode()
                )
            if not result["signature_verified"]:
                find(
                    "signature",
                    "Signature or algorithm mismatch",
                    "High",
                    "Explicit verification failed",
                    "Reject this token and confirm the trusted verification key.",
                )
        now = time.time()
        for k in ("exp", "iat", "nbf"):
            if k in p and (type(p[k]) not in (int, float) or not -1e11 < p[k] < 1e11):
                raise ValueError()
        if "exp" not in p or not p.get("iss") or not p.get("aud"):
            find(
                "binding",
                "Missing expected claim",
                "Low",
                [k for k in ("exp", "iss", "aud") if not p.get(k)],
                "Require expiry, issuer and audience when the application profile calls for them.",
                potential=True,
            )
        if p.get("exp", now + 1) <= now:
            find(
                "expired",
                "Expiry is in the past",
                "Medium",
                "exp ≤ local time",
                "Reject expired tokens. Check clock synchronization.",
            )
        if max(p.get("nbf", 0), p.get("iat", 0)) > now + 60 or any(
            k in p and "exp" in p and p[k] >= p["exp"] for k in ("nbf", "iat")
        ):
            find(
                "times",
                "Inconsistent or future token times",
                "Medium",
                "nbf / iat vs expiry or clock",
                "Check clock skew and issuer lifetime settings.",
            )
        if "PRIVATE KEY" in json.dumps(live, allow_nan=False).encode().decode():
            raise ValueError()
        return result
    except (ValueError, TypeError, RecursionError, OverflowError, UnsupportedAlgorithm):
        raise ValueError(
            "Invalid compact JWT, unsupported header or incompatible public key."
        ) from None


def authentication(find, live, storage, mfa, session, rotation):
    if storage in {"Plaintext", "Reversible", "Fast hash"}:
        find(
            "storage",
            "Unsafe password storage design",
            "High",
            storage,
            "Migrate to a salted, cost-tuned Argon2id password hash using a maintained library. Rehash on verified login and plan resets.",
        )
    if mfa == "Absent":
        find(
            "mfa",
            "No second factor reported",
            "Medium",
            mfa,
            "Require phishing-resistant MFA for high-impact access.",
            potential=True,
        )
    if session == "Unprotected":
        find(
            "session",
            "Session protections incomplete",
            "Medium",
            session,
            "Set Secure, HttpOnly and suitable SameSite cookie controls. Bound session lifetime and invalidate on logout.",
        )
    if rotation == "No":
        find(
            "rotation",
            "No session rotation after login",
            "Medium",
            rotation,
            "Issue a fresh session identifier on authentication or privilege changes.",
        )
    return dict(
        password_storage=storage,
        mfa=mfa,
        session=session,
        rotation=rotation,
        source="Operator declaration only. Work factor and implementation not tested.",
        guidance="Prefer Argon2id with a unique salt and tuned cost. https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html",
    )
