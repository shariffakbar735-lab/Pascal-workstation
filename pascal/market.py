"""Bounded JSON repository transport and verification. No executable archives."""

import re
from pathlib import Path
from urllib.parse import urlsplit

import pascal_sdk as sdk
from pascal_sdk import require
from pascal_sdk.starters import starters

from . import VERSION, documents, projects, providers, store

OFFICIAL = starters()
PINS = {sdk.digest(m) for m in OFFICIAL.values()}


def check(m):
    try:
        sdk.validate(m)
        require(
            not documents.SENSITIVE.search(sdk.canonical(m).decode()),
            "Remove sensitive data before packaging.",
        )
    except (KeyError, AttributeError, TypeError, RecursionError, OverflowError):
        raise ValueError("Malformed plugin manifest.") from None
    return m


def label(m, state):
    check(m)
    fingerprint = sdk.verify(m)
    if sdk.digest(m) in PINS:
        return "Official"
    if fingerprint and state["publishers"].get(fingerprint) == m["publisher"]:
        return "Verified publisher"
    if fingerprint:
        return "Community"
    return "Unverified"


def details(m, state):
    return dict(
        manifest=m,
        digest=sdk.digest(m),
        trust=label(m, state),
        fingerprint=sdk.verify(m),
        compatible=sdk.compatible(VERSION, m["pascal"]),
        featured=sdk.digest(m) in PINS
        and m["id"] in {"branch-name", "list-editor", "clean-lines"},
    )


def source(raw):
    require(isinstance(raw, str) and 0 < len(raw) < 1024, "Specify a source.")
    if raw.startswith("github:"):
        match = re.fullmatch(r"github:([\w.-]+)/([\w.-]+)@([\w.-]+)", raw)
        require(match, "Use github:owner/repository@ref.")
        raw = (
            "https://raw.githubusercontent.com/"
            + "/".join(match.groups())
            + "/index.json"
        )
    if raw.startswith("https://"):
        return sdk.https(raw)
    require(
        "://" not in raw and not raw.startswith(("\\\\", "//", "github:")),
        "Use HTTPS or a local repository.",
    )
    path = Path(raw).expanduser()
    if store.scope.get():
        path = projects.resolve(str(path), projects.get(store.scope.get()))
    require(
        path.is_absolute()
        and not path.is_symlink()
        and not str(path.resolve()).startswith(("\\\\", "//")),
        "Use an absolute local path without links.",
    )
    path = path.resolve(strict=True)
    from .permissions import _protected_path

    _protected_path(path)
    return str(path)


def local(path):
    def read(f):
        require(
            f.is_file()
            and not f.is_symlink()
            and f.suffix.lower() == ".json"
            and f.stat().st_size <= 1000000,
            "Select a bounded JSON index or package without links.",
        )
        with f.open("rb") as stream:
            return sdk.loads(stream.read(1000001))

    p = Path(path)
    if not p.is_dir():
        return read(p)
    if (p / "index.json").exists():
        return read(p / "index.json")
    if (p / "plugin.json").exists():
        return read(p / "plugin.json")
    packages = []
    total = 0
    for f in p.glob("*.pascal.json"):
        total += f.stat().st_size
        require(total <= 1000000 and len(packages) < 100, "Local repository too large.")
        packages.append(read(f))
    return {"format": sdk.INDEX, "packages": packages}


def fetch(url, ref=""):
    p = urlsplit(sdk.https(url))
    headers = {"Accept": "application/json"}
    if ref:
        sdk.key(ref)
        headers["Authorization"] = "Bearer " + projects.token_for(
            "@project:" + ref, url
        )
    data = providers.fetch("Compatible", "https://" + p.netloc, p.path or "/", headers)[
        0
    ]
    if ref:
        require(
            headers["Authorization"][7:] not in sdk.canonical(data).decode(),
            "Service reflected a credential.",
        )
    require(len(sdk.canonical(data)) <= 1000000, "Response too large.")
    return data


def unpack(data, state):
    require(type(data) is dict, "Expected package or registry.")
    if data.get("format") == sdk.INDEX:
        sdk.fields(data, "format packages")
        items = sdk.array(data["packages"], 100)
    else:
        items = [data]
    require(items, "No packages found.")
    found = {}
    for m in items:
        item = details(m, state)
        ident = m["id"], m["version"]
        require(ident not in found, "Conflicting duplicate release.")
        found[ident] = item
    return list(found.values())
