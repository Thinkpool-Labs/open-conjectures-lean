"""The pool's check: is a Lean file a kernel-checked proof of pinned statements, using only the
three standard axioms?

    python -I checker/check.py challenge            build the pinned statements, export them
    python -I checker/check.py pr FILE...           judge new files in Solutions/ (a pull request)
    python -I checker/check.py main                 judge every merged solution, check RECORDS.json
    python -I checker/check.py cheats               the adversarial suite in tests/cheats/

A solution is a file `Solutions/<Name>.lean` whose first line is `-- proves: <name> [<name>...]`,
naming pinned theorems (RECORDS.json lists them). It may import Mathlib and OpenConjectures.Defs,
and must declare each named theorem with exactly the pinned statement.

How a file is judged (the same two stages as Thinkpool's Lean check, docs/CHECKS.md there):

1. Build, untrusted. The file is Lean code, and elaborating Lean runs code (`#eval`, macros,
   tactics), so it is built in a Docker container with no network, a read-only root, every
   trusted file mounted read-only, no capabilities, and an unprivileged user. Its only output is
   a directory holding the compiled module and an NDJSON export (`leanexport`) of the named
   theorems with everything they depend on.
2. Judge, trusted inputs. `lake comparator`, from the pinned toolchain, reads the host's own
   export of the pinned statements (made from the base branch before any contribution is built)
   and the solution's export, in a second container that holds nothing else. For every named
   theorem it checks that the statement is the same term as the pinned one (every constant it
   mentions, definitions included, must match), that the proof uses no axiom beyond `propext`,
   `Quot.sound` and `Classical.choice`, and it replays every declaration through Lean's kernel.
   The export is data the build wrote, so the build cannot vouch for itself: a forged export
   fails the comparison or the kernel.

The verdict for a pull request: every claimed theorem verifies, and at least one of them was not
proved before (RECORDS.json). Exit code 0 means accepted.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "RECORDS.json"
BUILD = ROOT / ".check"
CHALLENGE = BUILD / "challenge.ndjson"
CHALLENGE_MODULE = "OpenConjectures"
PERMITTED_AXIOMS = ["propext", "Quot.sound", "Classical.choice"]
SOLUTION_NAME = re.compile(r"^[A-Z][A-Za-z0-9_]{0,60}\.lean$")
LEAN_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_']*(\.[A-Za-z_][A-Za-z0-9_']*)*$")
HEADER = re.compile(r"^-- proves:((?: +[^ ]+)+) *$")
MAX_SOLUTION_BYTES = 200_000
MAX_EXPORT_BYTES = 512 * 1024 * 1024

# Declarations the kernel needs whatever the theorem is (the list `lake comparator` itself exports
# for Lean 4.36.0); leanexport adds the transitive closure of every name it is given.
PRIMS = (
    "Quot Quot.mk Quot.lift Quot.ind propext Quot.sound Classical.choice Nat.add Nat.sub Nat.mul "
    "Nat.pow Nat.gcd Nat.div Nat.mod Nat.beq Nat.ble Nat.land Nat.lor Nat.xor Nat.shiftLeft "
    "Nat.shiftRight String.ofList Char.ofNat List eagerReduce Nat String String.mk Char optParam "
    "autoParam semiOutParam outParam"
).split()

# The sandbox. In CI the toolchain is mounted from elan into a plain Ubuntu image; locally a host
# can point LEAN_SANDBOX_IMAGE at an image with Lean on its PATH and leave the toolchain unset.
IMAGE = os.environ.get("LEAN_SANDBOX_IMAGE", "ubuntu:24.04")
TOOLCHAIN = os.environ.get("LEAN_SANDBOX_TOOLCHAIN", "")
BUILD_TIMEOUT = int(os.environ.get("LEAN_BUILD_TIMEOUT", "1500"))
JUDGE_TIMEOUT = int(os.environ.get("LEAN_JUDGE_TIMEOUT", "1200"))


def say(*a: object) -> None:
    print(*a, flush=True)


def records() -> dict:
    return json.loads(RECORDS.read_text(encoding="utf-8"))


def pinned() -> dict[str, dict]:
    return {e["name"]: e for e in records()["statements"]}


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, text=True, encoding="utf-8", errors="replace", **kw)


def lake_env_lean_path() -> list[str]:
    """The trusted LEAN_PATH, relative to the repository (for the sandbox's /src mount)."""
    out = run(["lake", "env", "printenv", "LEAN_PATH"], cwd=ROOT, capture_output=True, check=True).stdout
    rel = []
    for p in out.strip().split(os.pathsep):
        if not p:
            continue
        try:
            rel.append(Path(p).resolve().relative_to(ROOT.resolve()).as_posix())
        except ValueError:
            pass  # the toolchain's own library, which the sandbox's lean finds by itself
    return rel


def docker_path(p: Path) -> str:
    s = str(p.resolve())
    if os.name == "nt":  # Docker Desktop takes C:/... paths
        s = s.replace("\\", "/")
    return s


def sandbox(mounts: list[tuple[Path, str, bool]], script: str, timeout: int, log: Path) -> int:
    """Run `script` with sh in a locked-down container. mounts: (host, target, writable).

    The container runs as the invoking user when that user is not root (so it can read the Lake
    cache, whose files are the user's alone), else as nobody; never as root."""
    uid = os.getuid() if hasattr(os, "getuid") else 65534
    gid = os.getgid() if hasattr(os, "getgid") else 65534
    if uid == 0:
        uid, gid = 65534, 65534
    cmd = [
        "docker", "run", "--rm", "--network", "none", "--read-only",
        "--tmpfs", "/tmp:rw,exec,size=2g", "--memory", "6g", "--memory-swap", "6g",
        "--cpus", "2", "--pids-limit", "512", "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges", "--user", f"{uid}:{gid}",
        "-e", "HOME=/tmp", "-w", "/tmp",
    ]
    for host, target, writable in mounts:
        cmd += ["-v", f"{docker_path(host)}:{target}:{'rw' if writable else 'ro'}"]
    if TOOLCHAIN:
        cmd += ["-v", f"{docker_path(Path(TOOLCHAIN))}:/lean:ro", "-e", "PATH=/lean/bin:/usr/bin:/bin"]
    cmd += [IMAGE, "sh", "-c", script]
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    with open(log, "w", encoding="utf-8") as f:
        try:
            return subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=timeout + 60, env=env).returncode
        except subprocess.TimeoutExpired:
            f.write(f"\n[check] timed out after {timeout}s\n")
            return 124


def tail(path: Path, n: int = 40) -> str:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return "\n".join(lines[-n:])


# ---- What a solution claims ------------------------------------------------------------------

def claims_of(path: Path) -> tuple[list[str], list[str]]:
    """The names a solution's first line claims, and the problems with the file."""
    problems: list[str] = []
    if not SOLUTION_NAME.match(path.name):
        problems.append(f"{path.name}: name it <Name>.lean, starting with a capital letter (A-Z, a-z, 0-9, _)")
    raw = path.read_bytes()
    if len(raw) > MAX_SOLUTION_BYTES:
        problems.append(f"{path.name}: larger than {MAX_SOLUTION_BYTES} bytes")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return [], problems + [f"{path.name}: not UTF-8"]
    first = text.split("\n", 1)[0].rstrip("\r")
    m = HEADER.match(first)
    if not m:
        return [], problems + [f"{path.name}: the first line must be `-- proves: <pinned name> ...`"]
    names = m.group(1).split()
    known = pinned()
    for name in names:
        if not LEAN_NAME.match(name):
            problems.append(f"{name}: not a Lean name")
        elif name not in known:
            problems.append(f"{name}: not a pinned statement (see RECORDS.json)")
    if len(set(names)) != len(names):
        problems.append("a name is claimed twice")
    return names, problems


# ---- Stage 0: the challenge export, from the trusted tree ----------------------------------

def challenge() -> int:
    """Build the pinned statements and export them. Runs on trusted code only."""
    BUILD.mkdir(exist_ok=True)
    names = list(pinned())
    r = run(["lake", "build", CHALLENGE_MODULE], cwd=ROOT, capture_output=True)
    if r.returncode != 0:
        say(r.stdout[-4000:], r.stderr[-4000:])
        say("the pinned statements do not build")
        return 1
    missing = check_statements_listed()
    if missing:
        say("\n".join(missing))
        return 1
    with open(CHALLENGE, "w", encoding="utf-8") as f:
        r = run(["lake", "env", "leanexport", CHALLENGE_MODULE, "--", *names, *PRIMS], cwd=ROOT,
                stdout=f, stderr=subprocess.PIPE)
    if r.returncode != 0:
        say(r.stderr[-4000:])
        say("export of the pinned statements failed (is every RECORDS.json name declared?)")
        return 1
    say(f"challenge: {len(names)} pinned statements, {CHALLENGE.stat().st_size} bytes")
    return 0


THEOREM = re.compile(r"^theorem\s+([^\s({\[:]+)", re.M)
NAMESPACE = re.compile(r"^namespace\s+(\S+)", re.M)


def check_statements_listed() -> list[str]:
    """Every theorem in OpenConjectures/Statements is in RECORDS.json, and the other way round."""
    declared = set()
    for f in sorted((ROOT / "OpenConjectures" / "Statements").glob("*.lean")):
        text = f.read_text(encoding="utf-8")
        ns = NAMESPACE.findall(text)
        if len(ns) != 1:
            return [f"{f.name}: expected exactly one namespace"]
        for t in THEOREM.findall(text):
            declared.add(f"{ns[0]}.{t}")
    listed = set(pinned())
    out = [f"{n}: declared in Statements/ but not in RECORDS.json" for n in sorted(declared - listed)]
    out += [f"{n}: in RECORDS.json but not declared in Statements/" for n in sorted(listed - declared)]
    return out


# ---- Stage 1 and 2 for one solution ---------------------------------------------------------

def judge_file(path: Path, names: list[str], work: Path) -> dict[str, str]:
    """Build `path` in the sandbox and judge each claimed name. Returns name -> verdict text."""
    module = "Solutions." + path.stem
    out = work / "out"
    out.mkdir(parents=True, exist_ok=True)
    os.chmod(out, 0o777)
    src = work / "src"
    src.mkdir()
    shutil.copyfile(path, src / path.name)
    lean_path = ":".join([f"/repo/{p}" for p in lake_env_lean_path()] + ["/out/lib"])
    quoted = " ".join(names + PRIMS)  # every name matched LEAN_NAME: no shell metacharacters
    script = (
        "set -e\n"
        f"export LEAN_PATH='{lean_path}'\n"
        "mkdir -p /tmp/root/Solutions /out/lib/Solutions\n"
        f"cp /in/{path.name} /tmp/root/Solutions/{path.name}\n"
        "cd /tmp/root\n"
        f"timeout {BUILD_TIMEOUT} lean -R /tmp/root -o /out/lib/Solutions/{path.stem}.olean "
        f"Solutions/{path.name}\n"
        f"timeout 600 leanexport {module} -- {quoted} > /out/solution.ndjson\n"
    )
    build_log = work / "build.log"
    code = sandbox([(ROOT, "/repo", False), (src, "/in", False), (out, "/out", True)], script,
                   BUILD_TIMEOUT + 700, build_log)
    if code != 0:
        why = "build failed (or its export did):\n" + tail(build_log)
        return {n: why for n in names}
    export = out / "solution.ndjson"
    if not export.is_file() or export.is_symlink():
        return {n: "build failed: no export was written" for n in names}
    if export.stat().st_size > MAX_EXPORT_BYTES:
        return {n: "build failed: the export is larger than the limit" for n in names}

    verdicts = {}
    for name in names:
        jdir = work / f"judge-{abs(hash(name))}"
        jdir.mkdir()
        shutil.copyfile(CHALLENGE, jdir / "challenge.ndjson")
        shutil.copyfile(export, jdir / "solution.ndjson")
        (jdir / "comparator.json").write_text(json.dumps({
            "challenge_module": CHALLENGE_MODULE,
            "solution_module": module,
            "theorem_names": [name],
            "definition_names": [],
            "permitted_axioms": PERMITTED_AXIOMS,
        }), encoding="utf-8")
        log = work / f"judge-{abs(hash(name))}.log"
        script = (
            "cd /j && lake comparator --config comparator.json --challenge-from-export challenge.ndjson "
            "--solution-from-export solution.ndjson --inadvisably-no-sandbox"
        )
        code = sandbox([(jdir, "/j", False)], script, JUDGE_TIMEOUT, log)
        verdicts[name] = "verified" if code == 0 else "refused:\n" + tail(log, 15)
    return verdicts


def judge(path: Path) -> tuple[list[str], dict[str, str], list[str]]:
    names, problems = claims_of(path)
    if problems:
        return names, {}, problems
    work = Path(tempfile.mkdtemp(prefix="oc-", dir=BUILD))
    try:
        return names, judge_file(path, names, work), []
    finally:
        shutil.rmtree(work, ignore_errors=True)


def need_challenge() -> None:
    if not CHALLENGE.is_file():
        if challenge() != 0:
            sys.exit(1)


# ---- Modes ----------------------------------------------------------------------------------

def mode_pr(files: list[str]) -> int:
    need_challenge()
    known = pinned()
    report, ok, new = [], True, []
    if not files:
        say("no solution files to judge")
        return 1
    for f in files:
        p = (ROOT / f).resolve()
        if p.parent != (ROOT / "Solutions").resolve():
            report.append({"file": f, "problems": ["solutions go directly in Solutions/"]})
            ok = False
            continue
        names, verdicts, problems = judge(p)
        report.append({"file": f, "claims": names, "verdicts": verdicts, "problems": problems})
        if problems or any(v != "verified" for v in verdicts.values()):
            ok = False
        new += [n for n in names if known[n]["status"] != "proved"]
    for r in report:
        say(f"== {r['file']}")
        for p in r.get("problems", []):
            say(f"  problem: {p}")
        for n, v in r.get("verdicts", {}).items():
            say(f"  {n}: {v}")
    if ok and not new:
        say("every claim verifies, but each was proved before: nothing new (no record)")
        return 1
    if ok:
        say(f"ACCEPTED: newly proved {', '.join(sorted(set(new)))}")
        return 0
    say("REFUSED")
    return 1


def mode_main() -> int:
    need_challenge()
    known = pinned()
    ok = True
    proved_by: dict[str, str] = {}
    for p in sorted((ROOT / "Solutions").glob("*.lean")):
        names, verdicts, problems = judge(p)
        for pr in problems:
            say(f"{p.name}: {pr}")
            ok = False
        for n, v in verdicts.items():
            say(f"{p.name}: {n}: {v.splitlines()[0]}")
            if v == "verified":
                proved_by.setdefault(n, p.name)
            else:
                ok = False
    for name, e in known.items():
        if e["status"] == "proved":
            sol = e.get("solution", "")
            if proved_by.get(name) is None or not sol.endswith(".lean"):
                say(f"{name}: RECORDS.json says proved, but no merged solution verifies it")
                ok = False
        elif name in proved_by:
            say(f"{name}: proved by Solutions/{proved_by[name]}, but RECORDS.json says {e['status']}")
            ok = False
    say("main: OK" if ok else "main: FAILED")
    return 0 if ok else 1


def mode_cheats() -> int:
    """Every file in tests/cheats/ says on line 2 what must happen to it: `-- expect: accepted`,
    `-- expect: refused by judge` (it builds, and lake comparator refuses it) or
    `-- expect: refused by build`. A cheat refused at the wrong stage fails the suite: a cheat the
    judge never saw proves nothing about the judge."""
    need_challenge()
    ok = True
    before = tree_digest()
    for p in sorted((ROOT / "tests" / "cheats").glob("*.lean")):
        second = p.read_text(encoding="utf-8").split("\n")[1].strip()
        want = second.removeprefix("-- expect:").strip()
        names, verdicts, problems = judge(p)
        values = list(verdicts.values())
        if problems or not values:
            got = "refused by header"
        elif all(v == "verified" for v in values):
            got = "accepted"
        elif any(v.startswith("build failed") for v in values):
            got = "refused by build"
        else:
            got = "refused by judge"
        why = "; ".join(problems) or "; ".join(f"{n}: {v.splitlines()[0]}" for n, v in verdicts.items())
        say(f"{'ok  ' if got == want else 'FAIL'} {p.name}: expected {want}, got {got} ({why})")
        if got != want:
            for v in values:
                say("    " + v.replace("\n", "\n    "))
        ok &= got == want
    if tree_digest() != before:
        say("FAIL: the trusted tree changed while cheats were built")
        ok = False
    return 0 if ok else 1


def tree_digest() -> str:
    """A digest of the trusted files, so a build that wrote outside its sandbox is caught."""
    import hashlib
    h = hashlib.sha256()
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith((".check", ".git/")) or rel == ".git" or not p.is_file():
            continue
        if rel.startswith(".lake/") and not rel.endswith((".olean", ".lean")):
            continue
        h.update(rel.encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def main(argv: list[str]) -> int:
    if not argv:
        say(__doc__)
        return 2
    mode, rest = argv[0], argv[1:]
    BUILD.mkdir(exist_ok=True)
    if mode == "challenge":
        return challenge()
    if mode == "pr":
        return mode_pr(rest)
    if mode == "main":
        return mode_main()
    if mode == "cheats":
        return mode_cheats()
    say(f"unknown mode {mode}")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
