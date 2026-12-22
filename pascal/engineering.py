"""Project tools registered with the existing PASCAL dispatcher."""

import ast
import json
import tomllib
from pathlib import Path

from . import lifecycle, permissions, projects, store
from .engine import execute, field, tool


@tool(
    "project.dependencies",
    "Project dependencies",
    "Project checks",
    "Inspect local package manifests and the selected environment without installing software.",
    [field("path", "Directory", default=".", required=True)],
)
def dependencies(path):
    if not Path(path).is_dir():
        raise ValueError("Choose a project directory.")
    profile = projects.get(store.scope.get())["profile"]
    return {
        "environment": profile["environment"],
        "declared": profile["dependencies"],
        "runtime": projects.inspect_environment(profile),
        **projects.manifest_data(path),
    }


@tool(
    "project.debug",
    "Source diagnostics",
    "Project checks",
    "Check a Python, JSON or TOML file. Find syntax locations and inspect Python definitions without running the file.",
    [field("path", "Source file", required=True)],
)
def diagnose(path):
    file = Path(path)
    text = projects._read(file)
    suffix = file.suffix.lower()
    try:
        if suffix == ".py":
            tree = ast.parse(text)
            definitions = [
                {"line": n.lineno, "name": n.name, "kind": type(n).__name__}
                for n in ast.walk(tree)
                if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
            ]
            return {"valid": True, "definitions": definitions[:500]}
        if suffix == ".json":
            json.loads(text)
        elif suffix == ".toml":
            tomllib.loads(text)
        else:
            raise ValueError("Choose a .py, .json or .toml file.")
    except (SyntaxError, json.JSONDecodeError, tomllib.TOMLDecodeError) as exc:
        return {
            "valid": False,
            "line": getattr(exc, "lineno", None),
            "column": getattr(exc, "offset", getattr(exc, "colno", None)),
            "message": getattr(exc, "msg", str(exc)),
        }
    return {"valid": True, "lines": len(text.splitlines())}


@tool(
    "project.tests",
    "Run project tests",
    "Project checks",
    "Run a JSON list of local tool assertions. Each entry has tool, args and expected fields. Source files are never executed.",
    [field("path", "Test file", default="pascal-tests.json", required=True)],
)
def tests(path):
    cases = json.loads(projects._read(path))
    if not isinstance(cases, list) or not 1 <= len(cases) <= 32:
        raise ValueError("Provide 1–32 test cases.")
    for case in cases:
        if (
            not isinstance(case, dict)
            or set(case) != {"tool", "args", "expected"}
            or case["tool"] not in projects.AGENT_GRANTS - {"workflow.run"}
            or not isinstance(case["args"], dict)
        ):
            raise ValueError(
                "Choose a supported local transformation, arguments and expected output."
            )
    results = []
    lifecycle.progress(0, len(cases), "steps")
    for index, case in enumerate(cases, 1):
        token = lifecycle.step_number.set(index)
        try:
            claim = permissions.agent_claim.get()
            actual = execute(
                case["tool"],
                case["args"],
                "Agent" if claim else "Script",
                session=claim.session if claim else "project-tests",
            )
        finally:
            lifecycle.step_number.reset(token)
        ok = actual == case["expected"]
        row = {"case": index, "tool": case["tool"], "passed": ok}
        if not ok:
            row.update(expected=case["expected"], actual=actual)
        results.append(row)
        lifecycle.progress(index, len(cases), "steps")
    return {
        "passed": sum(r["passed"] for r in results),
        "total": len(cases),
        "cases": results,
    }
