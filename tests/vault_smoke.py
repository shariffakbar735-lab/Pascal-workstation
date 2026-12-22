"""Explicit live WinVault qualification. Uses only disposable project identities."""

import hashlib
import os
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path

import keyring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pascal import assistant, projects, providers, store

ORIGIN = "https://example.invalid"
NAME = "qualification"
REF = "@project:" + NAME


def denied(url):
    try:
        projects.token_for(REF, url)
    except PermissionError:
        return
    raise AssertionError("Credential was unexpectedly accessible")


def restarted(pid, digest):
    store.initialize()
    with projects.use(pid):
        assert (
            hashlib.sha256(projects.token_for(REF, ORIGIN).encode()).hexdigest()
            == digest
        )


def qualify():
    from keyring.backends.Windows import WinVaultKeyring

    assert isinstance(keyring.get_keyring(), WinVaultKeyring)
    with tempfile.TemporaryDirectory() as root:
        db = Path(root) / "state"
        os.environ["PASCAL_DATA_DIR"] = str(db)
        store.initialize()
        ids = []
        for n in ("alpha", "beta"):
            base = Path(root) / n
            base.mkdir()
            ids.append(projects.register(n, str(base))["id"])
        pid = ids[0]
        service = projects.credential_service(pid)
        secret = secrets.token_urlsafe(32)
        other = secrets.token_urlsafe(32)
        refs = [
            "api." + NAME,
            "api.other",
            providers.identity("OpenRouter", providers.BASES["OpenRouter"]),
        ]
        assert all(keyring.get_password(service, r) is None for r in refs)
        try:
            with projects.use(pid):
                assistant.configure("OpenRouter", "fixture", "", secret)
                assert providers.secret(providers.selected("provider")) == secret
                assistant.configure("OpenRouter", "fixture", "", other)
                assert providers.secret(providers.selected("provider")) == other
                with projects.use(pid):
                    assert (
                        keyring.get_password(
                            projects.credential_service(ids[1]), refs[2]
                        )
                        is None
                    )
                providers.remove("OpenRouter")
                assert keyring.get_password(service, refs[2]) is None
                print(
                    "OpenRouter disposable WinVault replacement, project isolation and removal passed. No cloud calls."
                )
                projects.secret("store", NAME, ORIGIN, secret)
                projects.secret("store", "other", ORIGIN, other)
                assert projects.token_for(REF, ORIGIN + "/v1") == secret
                assert projects.token_for("@project:other", ORIGIN) == other
                assert keyring.get_password(service, "embedding." + NAME) is None
                denied("https://different.invalid")
            with projects.use(ids[1]):
                denied(ORIGIN)
            subprocess.run(
                [
                    sys.executable,
                    __file__,
                    pid,
                    hashlib.sha256(secret.encode()).hexdigest(),
                ],
                check=True,
            )
            with projects.use(pid):
                projects.secret("forget", NAME)
                denied(ORIGIN)
                assert keyring.get_password(service, refs[0]) is None
                assert projects.token_for("@project:other", ORIGIN) == other
                keyring.delete_password(service, refs[1])
                try:
                    projects.token_for("@project:other", ORIGIN)
                except PermissionError:
                    pass
                else:
                    raise AssertionError("Missing key did not fail closed")
                projects.secret("forget", "other")
            for f in db.rglob("*"):
                if f.is_file():
                    content = f.read_bytes()
                    for value in (secret, other):
                        assert (
                            value.encode() not in content
                            and value.encode("utf-16le") not in content
                        )
        finally:
            for ref in refs:
                if keyring.get_password(service, ref) is not None:
                    keyring.delete_password(service, ref)
        print(
            "WinVault live checks passed for store, retrieval, two references, wrong purpose, origin, project, fresh process, revocation, missing entry, plaintext scan and cleanup."
        )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        restarted(*sys.argv[1:])
    else:
        qualify()
