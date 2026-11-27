"""Bring a pull request's contribution into the trusted tree, as data only.

    python -I pr_gate.py <trusted dir> <pr dir> <data dir> <base sha> <head sha> [<list file>]

The workflow checks out the base branch (trusted: the checker, the pinned statements, the records)
and, separately, the pull request's head. This script lists what the pull request changed against
the base, refuses it unless every change adds a new file directly inside the data directory, and
copies those files into the trusted tree. It runs nothing from the pull request.

- data dir `Solutions`: new `.lean` files named `<Name>.lean` (a capital letter first, then letters,
  digits or `_`), UTF-8, at most 200 kB, at most 5 per pull request. They are Lean code: the
  checker builds them only inside its sandbox (checker/check.py).
- data dir `attempts`: new `.json` files, UTF-8 JSON, as in every Thinkpool pool.

A pull request that edits a pinned statement, the definitions, the checker, the records, the tests,
the toolchain, the lakefile or a workflow is refused here, whatever its own copy of this file says,
because the workflow runs this from the base branch. So is a rename, a deletion, a symlink, a file
in a subdirectory, and a pull request that mixes solutions with attempts.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RULES = {
    "Solutions": {"name": re.compile(r"^[A-Z][A-Za-z0-9_]{0,60}\.lean$"), "max_files": 5,
                  "max_bytes": 200_000, "json": False},
    "attempts": {"name": re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,100}\.json$"), "max_files": 20,
                 "max_bytes": 64_000, "json": True},
}


def main(trusted: str, pr: str, data: str, base: str, head: str, listing: str = "") -> int:
    if data not in RULES:
        print(json.dumps({"gate": "refused", "problems": [f"unknown data directory {data}"]}))
        return 1
    rule = RULES[data]
    out = subprocess.run(
        ["git", "-C", pr, "diff", "--name-status", "--no-renames", "-z", f"{base}...{head}"],
        capture_output=True, check=True,
    ).stdout.decode("utf-8", "replace")
    parts = [p for p in out.split("\0") if p]
    changes = list(zip(parts[0::2], parts[1::2]))
    problems, take = [], []
    for status, path in changes:
        folder, _, name = path.rpartition("/")
        if folder != data or not rule["name"].match(name):
            problems.append(f"{path}: only new files directly in {data}/ named like {rule['name'].pattern} are accepted")
        elif status != "A":
            problems.append(f"{path}: contributions add new files; changing or removing one is a maintainer's job")
        else:
            take.append(path)
    if not changes:
        problems.append("the pull request changes nothing")
    if len(take) > rule["max_files"]:
        problems.append(f"at most {rule['max_files']} files per pull request")
    for path in take:
        src = Path(pr) / path
        if src.is_symlink() or not src.is_file():
            problems.append(f"{path}: not a regular file")
            continue
        if src.stat().st_size > rule["max_bytes"]:
            problems.append(f"{path}: larger than {rule['max_bytes']} bytes")
            continue
        try:
            text = src.read_bytes().decode("utf-8")
            if rule["json"]:
                json.loads(text)
        except Exception as e:  # noqa: BLE001
            problems.append(f"{path}: not UTF-8{' JSON' if rule['json'] else ''} ({e})")
            continue
        if (Path(trusted) / path).exists():
            problems.append(f"{path}: a file of that name exists on the base branch")
    if problems:
        print(json.dumps({"gate": "refused", "problems": problems}))
        return 1
    for path in take:
        dst = Path(trusted) / path
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(pr) / path, dst)
    if listing:
        Path(listing).write_text("".join(p + "\n" for p in take), encoding="utf-8")
    print(json.dumps({"gate": "ok", "files": take}))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
