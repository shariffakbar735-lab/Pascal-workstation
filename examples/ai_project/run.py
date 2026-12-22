"""Use the PASCAL CLI contract. No provider credentials or private PASCAL imports."""

import argparse
import json
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description="Save or run a single PASCAL project experiment."
    )
    parser.add_argument("project", help="Project ID from pascal projects list")
    parser.add_argument("action", choices=["library", "save", "evaluate", "trace"])
    parser.add_argument("--cli", default="pascal")
    parser.add_argument(
        "--file", type=Path, default=Path(__file__).with_name("retrieval.json")
    )
    parser.add_argument("--previous", type=int, default=0)
    parser.add_argument("--version", type=int)
    parser.add_argument("--case", type=int, default=1)
    parser.add_argument("--approval-id", help="Previously reviewed single-use decision")
    args = parser.parse_args()
    cmd = [args.cli, "--project", args.project, "run"]
    body = None
    if args.action == "library":
        cmd.append("experiment.library")
    elif args.action == "trace":
        cmd.append("ops.report")
    else:
        doc = json.loads(args.file.read_text(encoding="utf-8"))
        if doc["format"] != "pascal-experiment-1":
            parser.error("Select an exported experiment.")
        cfg = doc["definition"]
        if args.action == "save":
            cmd += [
                "experiment.save",
                "--name",
                doc["name"],
                "--previous",
                str(args.previous),
                "--stdin",
                "definition",
            ]
            body = json.dumps(cfg, ensure_ascii=True, allow_nan=False)
        else:
            mode = cfg["mode"]
            if mode != "Keyword":
                print(
                    "Model or embedding requests can incur charges. Review the saved version and endpoint in PASCAL before authorizing."
                )
            cmd += [
                "experiment.search" if mode == "Keyword" else "experiment.run",
                "--name",
                doc["name"],
                "--version",
                str(args.version or doc["version"]),
                "--case",
                str(args.case),
            ]
    if args.approval_id:
        cmd += ["--approval-id", args.approval_id]
    raise SystemExit(subprocess.run(cmd, input=body, text=True, check=False).returncode)


if __name__ == "__main__":
    main()
