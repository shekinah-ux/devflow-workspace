import json
import os
import subprocess
import sys


def run(cmd, cwd=None):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def test_detect_changes_no_git(tmp_path, monkeypatch):
    # Create a fake repo structure and call the script with no git available
    repo = tmp_path
    scripts = repo / "scripts"
    scripts.mkdir()
    detect = scripts / "detect_changes.py"
    # copy content from actual script path
    src = os.path.join(os.getcwd(), "scripts", "detect_changes.py")
    with open(src, "r") as f:
        detect.write_text(f.read())

    rc, out, err = run(f"python3 {detect} --staged", cwd=str(repo))
    # When not a git repo, script should exit with code 1 or print []
    assert rc in (1, 2) or out == "[]"
