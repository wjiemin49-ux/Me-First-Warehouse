from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


TRACKER_MAIN = Path(r"D:\me\脚本\tools\skill_usage_tracker\main.py")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Proxy to the local skill usage tracker CLI.")
    parser.add_argument("view", choices=["top", "daily", "skill", "runtime", "doctor"])
    parser.add_argument("--skill-name")
    parser.add_argument("--limit", type=int, default=20)
    return parser


def main() -> int:
    args = build_parser().parse_args()

    command = [sys.executable, str(TRACKER_MAIN)]
    if args.view == "doctor":
        command.extend(["doctor", "--json"])
    elif args.view == "runtime":
        command.extend(["report", "runtime", "--json"])
    elif args.view == "daily":
        command.extend(["report", "daily", "--json"])
    elif args.view == "top":
        command.extend(["report", "top", "--limit", str(args.limit), "--json"])
    else:
        if not args.skill_name:
            raise SystemExit("--skill-name is required when view=skill")
        command.extend(["report", "skill", args.skill_name, "--json"])

    completed = subprocess.run(command, check=False)
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
