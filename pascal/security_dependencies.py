"""Static manifest inventory and explicitly selected package advisories. No install hooks."""

import hashlib
import http.client
import json
import re
import time
import tomllib
from xml.etree import ElementTree

from . import documents, lifecycle, projects, store
from .security_files import acquire

ECOSYSTEMS = ["PyPI", "npm", "crates.io", "Maven", "ConanCenter"]
MANIFESTS = {
    "requirements.txt",
    "pyproject.toml",
    "poetry.lock",
    "Pipfile.lock",
    "package.json",
    "package-lock.json",
    "Cargo.toml",
    "Cargo.lock",
    "pom.xml",
    "vcpkg.json",
    "conanfile.txt",
}
# GHSA affected intervals and published CVSS 3.1 base scores, reviewed 2026-12-18.
ADVISORIES = {
    ("PyPI", "requests"): (
        "2.32.0",
        "CVE-2024-35195",
        "GHSA-9wx4-h78v-vm56",
        5.6,
        "Medium",
    ),
    ("npm", "lodash"): (
        "4.17.21",
        "CVE-2021-23337",
        "GHSA-35jh-r3h4-6jhm",
        7.2,
        "High",
    ),
    ("npm", "lodash-es"): (
        "4.17.21",
        "CVE-2021-23337",
        "GHSA-35jh-r3h4-6jhm",
        7.2,
        "High",
    ),
}
COVERAGE = "GitHub Advisory Database subset reviewed 2026-12-18. Two advisories for requests, lodash and lodash-es. Numeric versions only. Unlisted versions are not cleared."
NAME = r"@?[a-zA-Z0-9_][\w.-]{0,90}(?:[/:][\w.-]{1,90})?"
NUMBER = r"\d{1,8}(?:\.\d{1,8}){0,3}"


def valid_name(name):
    return (
        isinstance(name, str)
        and re.fullmatch(NAME, name, re.ASCII)
        and not documents.SENSITIVE.search(name)
    )


def number(value):
    if re.fullmatch(NUMBER, value):
        return tuple(int(i) for i in value.split(".")) + (0,) * (3 - value.count("."))


def validate(v):
    if (
        not valid_name(v["package"])
        or not number(v["version"])
        or v.get("latest")
        and not number(v["latest"])
    ):
        raise ValueError(
            "Enter a public package coordinate and numeric release versions only."
        )
    if v["ecosystem"] == "Maven" and ":" not in v["package"]:
        raise ValueError("Use group:artifact for Maven.")


def check(find, eco, name, version, source):
    item = ADVISORIES.get((eco, name.lower() if eco == "PyPI" else name))
    if item and number(version) and number(version) < number(item[0]):
        fixed, cve, ghsa, score, severity = item
        find(
            ghsa,
            "Version within published affected range",
            severity,
            dict(file=source, version=version, affected="< " + fixed, cvss_v3_1=score),
            "Review applicability and current advisories. Test a supported release at or above "
            + fixed
            + " in a branch and check the lockfile before deployment.",
            name,
            potential=True,
            advisories=[cve, ghsa],
            reference="https://github.com/advisories/" + ghsa,
        )


def assess(find, live, ecosystem, package, version, latest=""):
    check(find, ecosystem, package, version, "Operator inventory")
    if latest and number(latest) > number(version):
        find(
            "outdated",
            "Older than supplied baseline",
            "Low",
            dict(observed=version, baseline=latest),
            "Verify the upstream release, review breaking changes and test on a branch.",
            package,
        )
    return dict(
        ecosystem=ecosystem,
        package=package,
        version=version,
        baseline=latest or None,
        coverage=COVERAGE,
    )


def query(body):
    conn = http.client.HTTPSConnection("api.osv.dev", timeout=lifecycle.remaining(8))
    try:
        conn.request(
            "POST",
            "/v1/query",
            json.dumps(body).encode(),
            {"Content-Type": "application/json", "Accept": "application/json"},
        )
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError("OSV did not return a successful response.")
        data = bytearray()
        while len(data) <= 1048576:
            lifecycle.checkpoint()
            chunk = response.read1(16384)
            if not chunk:
                break
            data.extend(chunk)
        if len(data) > 1048576:
            raise ValueError("Response exceeds 1 MiB. Review OSV directly.")
        return json.loads(data)
    finally:
        conn.close()


def osv(find, live, ecosystem, package, version):
    raw = query(dict(package=dict(ecosystem=ecosystem, name=package), version=version))
    if (
        not isinstance(raw, dict)
        or raw.get("error")
        or not isinstance(raw.get("vulns", []), list)
    ):
        raise ValueError("Unsupported OSV response.")
    results = raw.get("vulns", [])
    used = 0
    for row in results[:40]:
        if row.get("withdrawn"):
            continue
        vid = row.get("id", "")
        if not re.fullmatch(r"[A-Za-z0-9-]{4,90}", vid):
            raise ValueError("Unexpected advisory identifier.")
        ids = [vid] + [
            a for a in row.get("aliases", [])[:10] if re.fullmatch(r"CVE-\d{4}-\d+", a)
        ]
        level = str(row.get("database_specific", {}).get("severity", "")).title()
        if level == "Moderate":
            level = "Medium"
        if level not in {"Low", "Medium", "High", "Critical"}:
            level = "Informational"
        vectors = [
            s.get("score")
            for s in row.get("severity", [])[:4]
            if re.fullmatch(r"CVSS:[0-9A-Z.:/]{1,200}", str(s.get("score", "")))
        ]
        find(
            "osv-" + vid,
            "OSV package version match",
            level,
            dict(version=version, cvss_vectors=vectors),
            "Check applicability, fixed versions and vendor guidance in the linked advisory. Test upgrades before changing deployment.",
            package,
            potential=True,
            advisories=ids,
            reference="https://osv.dev/vulnerability/" + vid,
        )
        used += 1
    return dict(
        ecosystem=ecosystem,
        package=package,
        version=version,
        source="https://api.osv.dev/v1/query",
        retrieved=time.time(),
        advisories=used,
        partial=bool(raw.get("next_page_token")) or len(results) > 40,
        coverage="One page, first 40 records. Unrated matches shown as informational. No matches does not rule out exposure.",
    )


def parse(name, text):
    result = []

    def add(eco, key, version="", license=None, parent="root", locked=False):
        if not valid_name(key) or len(result) >= 500:
            return
        if not isinstance(version, str) or not re.fullmatch(
            r"[<>=~!^*\d., x+-]{1,64}", version
        ):
            version = ""
        if (
            not isinstance(license, str)
            or not re.fullmatch(r"[\w. ()+-]{1,80}", license)
            or documents.SENSITIVE.search(license)
        ):
            license = None
        exact = (
            version.startswith("==")
            or locked
            or eco in {"npm", "Maven", "ConanCenter"}
            and bool(number(version))
        )
        resolved = version.removeprefix("==") if exact else ""
        result.append(
            dict(
                ecosystem=eco,
                name=key,
                requirement=version or "Undetermined",
                version=resolved if number(resolved) else None,
                license=license,
                source=name,
                parent=parent if valid_name(parent) else "nested",
            )
        )

    if name in {"requirements.txt", "pyproject.toml"}:
        lines = (
            text.splitlines()
            if name == "requirements.txt"
            else tomllib.loads(text).get("project", {}).get("dependencies", [])
        )
        for line in lines:
            m = re.fullmatch(
                r"([\w.-]+)(?:\[[\w,-]+\])?\s*([<>=!~\d.,* ]*)",
                line.split("#")[0].split(";")[0].strip(),
            )
            if m:
                add("PyPI", m[1], m[2])
    elif name == "Pipfile.lock":
        doc = json.loads(text)
        for group in ("default", "develop"):
            for key, v in doc.get(group, {}).items():
                add("PyPI", key, v.get("version"))
    elif name in {"poetry.lock", "Cargo.lock"}:
        eco = "PyPI" if name == "poetry.lock" else "crates.io"
        for row in tomllib.loads(text).get("package", []):
            add(eco, row["name"], row.get("version"), row.get("license"), "lock", True)
            for dep in list(row.get("dependencies", []))[:32]:
                add(eco, dep.split(" ")[0], parent=row["name"])
    elif name == "Cargo.toml":
        doc = tomllib.loads(text)
        for group in ("dependencies", "dev-dependencies", "build-dependencies"):
            for k, v in doc.get(group, {}).items():
                add("crates.io", k, v.get("version") if isinstance(v, dict) else v)
    elif name in {"package.json", "package-lock.json"}:
        doc = json.loads(text)
        for path, row in doc.get("packages", {"": doc}).items():
            parent = path.split("node_modules/")[-1] or "root"
            if path:
                add("npm", parent, row.get("version"), row.get("license"), "lock", True)
            for kind in ("dependencies", "devDependencies", "optionalDependencies"):
                for k, v in row.get(kind, {}).items():
                    add(
                        "npm",
                        k,
                        v.get("version") if isinstance(v, dict) else v,
                        parent=parent,
                    )
    elif name == "pom.xml":
        if "<!" in re.sub(r"<!--[^>]*-->", "", text):
            raise ValueError()
        for node in ElementTree.fromstring(text).iter():
            if node.tag.split("}")[-1] == "dependency":
                v = {x.tag.split("}")[-1]: x.text for x in node}
                add("Maven", v["groupId"] + ":" + v["artifactId"], v.get("version"))
    elif name == "vcpkg.json":
        for v in json.loads(text).get("dependencies", []):
            if isinstance(v, dict):
                add("vcpkg", v["name"], ">=" + v.get("version>=", ""))
            else:
                add("vcpkg", v)
    elif name == "conanfile.txt":
        for m in re.finditer(r"^([\w.-]+)/([\d.]+)\s*$", text, re.M):
            add("ConanCenter", *m.groups())
    return result


def baselines(text):
    versions = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        words = line.split()
        if (
            len(words) != 3
            or words[0] not in ECOSYSTEMS + ["vcpkg"]
            or not valid_name(words[1])
            or not number(words[2])
            or tuple(words[:2]) in versions
        ):
            raise ValueError(
                "Use one ecosystem, package and numeric version per line without duplicate entries."
            )
        versions[tuple(words[:2])] = words[2]
    return versions


def dependencies(find, live, rows, baseline=""):
    versions = baselines(baseline)
    items = []
    manifests = []
    seen = set()
    for i, (path, s) in enumerate(rows):
        data = acquire(path, s)
        info = dict(file=path.name, sha256=hashlib.sha256(data).hexdigest())
        manifests.append(info)
        try:
            found = parse(path.name, data.decode("utf-8-sig"))
            info.update(records=len(found), limited=len(found) >= 500)
            items.extend(found)
        except (
            ValueError,
            KeyError,
            AttributeError,
            TypeError,
            RecursionError,
            ElementTree.ParseError,
            IndexError,
        ):
            info["unreadable"] = True
        lifecycle.progress(i + 1, len(rows))
    for item in items[:500]:
        key = (item["ecosystem"], item["name"], item["version"], item["source"])
        if key[2] and key not in seen:
            check(find, *key)
            latest = versions.get(key[:2])
            if latest and number(key[2]) < number(latest):
                find(
                    "outdated",
                    "Dependency older than supplied baseline",
                    "Low",
                    dict(manifest=key[3], observed=key[2], baseline=latest),
                    "Validate the supplied release against vendor guidance. Test the upgrade in a branch, compare the lockfile and retain a rollback commit.",
                    key[1],
                )
            seen.add(key)
    repo = {}
    if store.scope.get():
        p = projects.get(store.scope.get())["profile"]
        repo = dict(
            repository=p["repository"],
            github=p["github"],
            declared_dependencies=len(p["dependencies"]),
        )
    return dict(
        manifests=manifests,
        dependencies=items[:500],
        limited=len(items) > 500,
        supplied_baselines=[
            dict(ecosystem=eco, package=name, version=v)
            for (eco, name), v in versions.items()
        ],
        project_metadata=repo,
        coverage=COVERAGE
        + " Static relationships and available license labels only. Constraints are not installed versions. Missing or malformed records can be skipped. Review changes in Git Manager.",
    )
