"""Optional Windows toolchain qualification with a disposable offline wheelhouse."""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import test_development

from pascal import projects


def qualify():
    case = test_development.DevelopmentTests()
    try:
        case.setUp()
        case.debugger(
            "Node.js",
            "sample.ts",
            "let x: number = 1;\nlet y: number = x+2;\nconsole.log(y);\n",
        )
        print(
            "Node runtime loaded TypeScript, paused and stepped with watch x and output 3.",
            flush=True,
        )
        shutil.copytree(ROOT / "build/pytest9", case.p / "wheels")
        (case.p / "requirements.txt").write_text(
            "--no-index\n--find-links ./wheels\npytest==8.4.2\n"
        )
        (case.p / "test_ops.py").write_text(
            "import pytest\ndef test_sum():assert 1+2==3\n@pytest.mark.skip(reason='fixture')\ndef test_skip():pass\n"
        )
        call = case.call
        call("package", action="Create .venv")
        projects.configure(case.pid, {"environment_dir": ".venv"})
        call("package", action="pip requirements")
        assert "pytest" in call("package", action="pip list")["stdout"]
        assert call("package", action="pip check")["exit_code"] == 0
        result = call("run", recipe="pytest")
        print("pytest suite", result["report"]["counts"], flush=True)
        assert result["report"]["counts"] == dict(
            passed=1, skipped=1, failed=0, errored=0
        )
        one = call("run", recipe="pytest", arguments='["test_ops.py::test_sum"]')
        assert (
            len(one["report"]["cases"]) == 1 and one["report"]["counts"]["passed"] == 1
        )
        call("package", action="pip remove", value="pytest")
        assert "pytest" not in call("package", action="pip list")["stdout"]
        print(
            "Disposable .venv, requirements.txt from local wheels, dependency check, individual test and package removal verified."
        )
    finally:
        case.doCleanups()


if __name__ == "__main__":
    qualify()
