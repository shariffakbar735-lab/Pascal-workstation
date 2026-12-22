"""Offline SDK commands. Private key material never enters the package."""

import argparse
import getpass
import json
import sys
from pathlib import Path

from . import digest, loads, registry, sign, test, validate, verify
from .starters import starters


def write(path, obj):
    with Path(path).open("x", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def main():
    p = argparse.ArgumentParser(prog="python -m pascal_sdk")
    p.add_argument(
        "action",
        choices=[
            "templates",
            "new",
            "check",
            "test",
            "build",
            "sign",
            "index",
            "run",
            "keygen",
        ],
    )
    p.add_argument("args", nargs="*")
    a = p.parse_args()
    args = a.args
    if a.action == "templates":
        print("\n".join(starters()))
        return
    if a.action == "new":
        folder = Path(args[1])
        sample = starters()[args[0]]
        folder.mkdir(parents=True, exist_ok=False)
        sample.update(
            publisher="Local developer",
            author="Local developer",
            id="local-" + sample["id"],
        )
        write(folder / "plugin.json", sample)
        return
    if a.action == "index":
        write(args[0], registry(*(loads(Path(f).read_bytes()) for f in args[1:])))
        return
    if a.action in ("sign", "keygen"):
        from cryptography.hazmat.primitives import serialization as ser
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        password = getpass.getpass("Signing key passphrase: ").encode()
        if not password:
            raise ValueError("A passphrase is required.")
        if a.action == "keygen":
            key = Ed25519PrivateKey.generate()
            with Path(args[0]).open("xb") as f:
                f.write(
                    key.private_bytes(
                        ser.Encoding.PEM,
                        ser.PrivateFormat.PKCS8,
                        ser.BestAvailableEncryption(password),
                    )
                )
            return
        key = ser.load_pem_private_key(Path(args[1]).read_bytes(), password)
        if not isinstance(key, Ed25519PrivateKey):
            raise ValueError("Use an Ed25519 key.")
        write(args[2], sign(loads(Path(args[0]).read_bytes()), key))
        return
    if a.action == "run":
        import subprocess

        from . import package_id

        m = validate(loads(Path(args[0]).read_bytes()))
        if not any(
            t["id"] == args[2] and t["handler"] == "pipeline" for t in m["tools"]
        ):
            raise ValueError("Explicit installed transform required.")
        raise SystemExit(
            subprocess.run(
                [
                    str(Path(args[1]).resolve(strict=True)),
                    package_id(m, args[2]),
                    "--text",
                    args[3],
                ],
                check=False,
            ).returncode
        )
    m = validate(loads(Path(args[0]).read_bytes()))
    if a.action == "build":
        write(args[1], m)
    elif a.action == "test":
        print(test(m, args[1], args[2]))
    else:
        print(m["id"], m["version"], digest(m), verify(m) or "unsigned")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, IndexError, KeyError, TypeError, OSError) as exc:
        sys.exit("SDK error: " + str(exc))
