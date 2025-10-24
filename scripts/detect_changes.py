#!/usr/bin/env python3
"""Detect which packages under `packages/` changed in a given git range or staged files.

Outputs a JSON array of package names to stdout. Exit codes:
0 = found package(s), 2 = no package changes, 1 = error
"""
import argparse
import json
import os
import subprocess
import sys


def run_git(cmd_args):
    try:
        res = subprocess.run(["git"] + cmd_args, capture_output=True, text=True, check=True)
        return res.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"git command failed: {' '.join(e.cmd)}\n{e.stderr}", file=sys.stderr)
        raise


def detect_packages_from_files(files):
    packages = set()
    for f in files:
        f = f.strip()
        if not f:
            continue
        parts = f.split(os.sep)
        if len(parts) >= 2 and parts[0] == "packages":
            packages.add(parts[1])
        else:
            # mark global change
            packages.add("__global__")
    return sorted(packages)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--range", help="git range to diff, e.g. origin/main...HEAD")
    parser.add_argument("--staged", action="store_true", help="use staged changes (git diff --name-only --cached)")
    args = parser.parse_args()

    try:
        if args.staged:
            out = run_git(["diff", "--name-only", "--cached"])
        elif args.range:
            out = run_git(["diff", "--name-only", args.range])
        else:
            # default to last commit
            out = run_git(["diff", "--name-only", "HEAD~1..HEAD"]) if run_git(["rev-parse", "--verify", "HEAD"]) else ""

        files = out.splitlines() if out else []
        packages = detect_packages_from_files(files)
        # If only global changes and no package touched, return special code 2
        if not packages or (len(packages) == 1 and packages[0] == "__global__"):
            print(json.dumps([]))
            return 2

        # Filter out the global marker when packages exist
        packages = [p for p in packages if p != "__global__"]
        print(json.dumps(packages))
        return 0
    except Exception:
        print("[]")
        return 1


if __name__ == "__main__":
    rc = main()
    sys.exit(rc)
