"""The pull-request gate, the solution header and the attempts log. No Lean needed:
python -m pytest tests -q. The Lean side (the sandboxed build and the judge) is tested by
`python -I checker/check.py cheats`, which main.yml runs on every push."""
from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "checker"))

import check  # noqa: E402
from attempts_check import judge  # noqa: E402

GATE = str(ROOT / ".github" / "pr_gate.py")
POOL = "open-conjectures-lean"
SIX = "CollatzConjecture.collatz_conjecture.variants.six"


def git_repo(tmp_path: Path) -> tuple[Path, list[str], str]:
    if shutil.which("git") is None:
        pytest.skip("needs git")
    repo = tmp_path / "pr"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false"]
    (repo / "README.md").write_text("x")
    (repo / "OpenConjectures").mkdir()
    (repo / "OpenConjectures" / "Defs.lean").write_text("def x := 1\n")
    (repo / "Solutions").mkdir()
    (repo / "Solutions" / "Old.lean").write_text("-- old\n")
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-qm", "base"], check=True)
    base = subprocess.run(g + ["rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    return repo, g, base


def commit(repo: Path, g: list[str]) -> str:
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-qm", "change"], check=True)
    return subprocess.run(g + ["rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()


def gate(tmp_path: Path, repo: Path, data: str, base: str, head: str):
    trusted = tmp_path / "trusted"
    trusted.mkdir(exist_ok=True)
    listing = tmp_path / "list.txt"
    r = subprocess.run([sys.executable, "-I", GATE, str(trusted), str(repo), data, base, head, str(listing)],
                       capture_output=True, text=True)
    return r, trusted, listing


def test_gate_takes_a_new_solution(tmp_path):
    repo, g, base = git_repo(tmp_path)
    (repo / "Solutions" / "MyProof.lean").write_text(f"-- proves: {SIX}\n")
    head = commit(repo, g)
    r, trusted, listing = gate(tmp_path, repo, "Solutions", base, head)
    assert r.returncode == 0, r.stdout
    assert (trusted / "Solutions" / "MyProof.lean").exists()
    assert listing.read_text().split() == ["Solutions/MyProof.lean"]


@pytest.mark.parametrize("path,content", [
    ("OpenConjectures/Defs.lean", "def x := 2\n"),            # editing a pinned file
    ("OpenConjectures/Statements/New.lean", "theorem t : True := trivial\n"),
    ("Solutions/Old.lean", "-- changed\n"),                   # editing a merged solution
    ("Solutions/sub/Deep.lean", "x\n"),                       # a subdirectory
    ("Solutions/lower.lean", "x\n"),                          # not a module name
    ("Solutions/Bad-Name.lean", "x\n"),
    ("Solutions/Proof.olean", "x\n"),                         # not a source file
    ("lakefile.toml", "x\n"),
    ("lean-toolchain", "leanprover/lean4:v4.0.0\n"),
    (".github/workflows/check.yml", "x\n"),
    ("RECORDS.json", "{}\n"),
    ("checker/check.py", "x\n"),
    ("attempts/a.json", "{}\n"),                              # attempts go through their own gate
])
def test_gate_refuses_everything_else(tmp_path, path, content):
    repo, g, base = git_repo(tmp_path)
    p = repo / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content)
    (repo / "Solutions" / "Fine.lean").write_text(f"-- proves: {SIX}\n")
    head = commit(repo, g)
    r, trusted, _ = gate(tmp_path, repo, "Solutions", base, head)
    assert r.returncode == 1 and "refused" in r.stdout, r.stdout
    assert not (trusted / "Solutions" / "Fine.lean").exists()


def test_gate_refuses_a_deletion_and_a_symlink(tmp_path):
    repo, g, base = git_repo(tmp_path)
    (repo / "Solutions" / "Old.lean").unlink()
    head = commit(repo, g)
    r, _, _ = gate(tmp_path, repo, "Solutions", base, head)
    assert r.returncode == 1
    repo2 = tmp_path / "second"
    repo2.mkdir()
    repo, g, base = git_repo(repo2)
    try:
        (repo / "Solutions" / "Link.lean").symlink_to("/etc/passwd")
    except OSError:
        pytest.skip("no symlinks here")
    head = commit(repo, g)
    r, _, _ = gate(repo2, repo, "Solutions", base, head)
    assert r.returncode == 1 and "regular file" in r.stdout


def test_gate_refuses_too_many_and_too_big(tmp_path):
    repo, g, base = git_repo(tmp_path)
    for i in range(6):
        (repo / "Solutions" / f"P{i}.lean").write_text("x\n")
    head = commit(repo, g)
    r, _, _ = gate(tmp_path, repo, "Solutions", base, head)
    assert r.returncode == 1 and "at most 5" in r.stdout
    repo2 = tmp_path / "second"
    repo2.mkdir()
    repo, g, base = git_repo(repo2)
    (repo / "Solutions" / "Big.lean").write_text("x" * 200_001)
    head = commit(repo, g)
    r, _, _ = gate(repo2, repo, "Solutions", base, head)
    assert r.returncode == 1 and "larger" in r.stdout


def test_the_gates_keep_solutions_and_attempts_apart(tmp_path):
    repo, g, base = git_repo(tmp_path)
    (repo / "attempts").mkdir()
    (repo / "attempts" / "a.json").write_text(json.dumps({"x": 1}))
    head = commit(repo, g)
    ok, trusted, _ = gate(tmp_path, repo, "attempts", base, head)
    assert ok.returncode == 0 and (trusted / "attempts" / "a.json").exists(), ok.stdout
    refused, _, _ = gate(tmp_path, repo, "Solutions", base, head)
    assert refused.returncode == 1


# ---- The header a solution starts with -------------------------------------------------------

def header(tmp_path: Path, first: str, name: str = "MyProof.lean"):
    p = tmp_path / name
    p.write_text(first + "\nmodule\n", encoding="utf-8")
    return check.claims_of(p)


def test_header_names_pinned_statements(tmp_path):
    names, problems = header(tmp_path, f"-- proves: {SIX} Erdos242.erdos_242.variants.five")
    assert problems == [] and names == [SIX, "Erdos242.erdos_242.variants.five"]


@pytest.mark.parametrize("first", [
    "-- proves:",
    "-- proves: Nat.add_comm",                  # not pinned
    f"-- proves: {SIX} {SIX}",                  # twice
    f"-- proves: {SIX}; rm -rf /",              # not a name
    f"-- proves: $(touch x)",
    f"--proves: {SIX}",
    f"import Mathlib",
])
def test_header_refusals(tmp_path, first):
    _, problems = header(tmp_path, first)
    assert problems


def test_header_refuses_a_bad_file_name(tmp_path):
    _, problems = header(tmp_path, f"-- proves: {SIX}", "lower.lean")
    assert problems


def test_every_pinned_statement_is_in_the_records():
    assert check.check_statements_listed() == []
    names = [e["name"] for e in check.records()["statements"]]
    assert len(names) == len(set(names))
    for e in check.records()["statements"]:
        assert e["kind"] in {"conjecture", "partial", "warmup"}
        assert e["status"] in {"open", "proved"}
        assert check.LEAN_NAME.match(e["name"])


def test_cheats_say_what_they_expect():
    files = sorted((ROOT / "tests" / "cheats").glob("*.lean"))
    assert len(files) >= 10
    for p in files:
        lines = p.read_text(encoding="utf-8").split("\n")
        names, problems = check.claims_of(p)
        assert problems == [], (p.name, problems)
        assert lines[1] in {"-- expect: accepted", "-- expect: refused by judge", "-- expect: refused by build"}, p.name


# ---- The attempts log ------------------------------------------------------------------------

GOOD = {
    "schema": "thinkpool-attempt/1",
    "pool": POOL,
    "author": "octocat",
    "date": "2026-11-27",
    "target": "Erdos242.erdos_242.variants.mordell",
    "approach": "Proved the classical identities for each residue class mod 840.\nSecond line.",
    "best_value": "all classes but 3",
    "outcome": "partial",
    "why": "Three classes need an identity I could not make norm_num close.",
    "compute": {"hours": 6.5, "hardware": "laptop, 8 cores"},
    "artifact": {"url": "https://github.com/octocat/try/blob/0123abc/Mordell.lean", "path": "Mordell.lean",
                 "sha256": "0" * 64},
    "references": ["https://arxiv.org/abs/1407.4897"],
    "tags": ["identities"],
}


def test_good_attempt():
    assert judge(copy.deepcopy(GOOD), POOL)["verdict"] == "VALID"


@pytest.mark.parametrize("change", [
    {"pool": "another-pool"},
    {"date": "2099-01-01"},
    {"outcome": "record"},
    {"approach": "hidden " + chr(0x202E) + "override"},
    {"artifact": {"url": "https://evil.example/x"}},
    {"extra": 1},
])
def test_attempt_refusals(change):
    bad = copy.deepcopy(GOOD)
    bad.update(change)
    with pytest.raises(ValueError):
        judge(bad, POOL)
