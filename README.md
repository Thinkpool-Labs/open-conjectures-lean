# Open conjectures, in Lean

**Prove a famous open conjecture, or a piece of one, and have Lean's kernel say so.**
A Thinkpool pool. Every target here is a Lean 4 statement pinned against Mathlib: six open problems
from [Formal Conjectures](https://github.com/google-deepmind/formal-conjectures) (Google DeepMind's
collection of open problems stated in Lean), each with special cases and partial results beside it,
from warm-ups an afternoon closes to the conjectures themselves.

| problem | open since | pinned beside it |
| --- | --- | --- |
| Erdős–Straus: 4/n = 1/x + 1/y + 1/z (Erdős #242) | 1948 | n = 5; n even; n ≡ 3 mod 4; n ≡ 2 mod 3; n ≤ 200; Mordell's classes mod 840; Schinzel's generalisation |
| Collatz (Erdős #1135) | 1937 | 6 and 27; powers of two; n ≤ 1000; n ≡ 1 mod 4 drops; "every n drops" (equivalent) |
| No odd perfect number | antiquity | 28 is perfect; not a prime power; ≥ 3 and ≥ 4 distinct primes; 105 ∤ n |
| Union-closed sets (Frankl) | 1979 | a singleton; a 2-set (Sarvate–Renaud); subsets of 3 and of 4 points; the tight case |
| Lonely runner | 1967 | 1, 2, 3 and 4 runners |
| Graceful trees (Ringel–Kotzig) | 1963 | stars; paths; trees on ≤ 8 vertices |

36 pinned statements in all; [RECORDS.json](RECORDS.json) lists each with its kind (`conjecture`,
`partial`, `warmup`), its source and whether it is proved yet. Most partial results are known on
paper and have never been formalised: formalising one is real work and is credited here as such.

## What a contribution is

One new file, `Solutions/<Name>.lean`, whose first line names the pinned theorems it proves:

```lean
-- proves: CollatzConjecture.collatz_conjecture.variants.six
module

public import OpenConjectures.Defs

public section

namespace CollatzConjecture

theorem collatz_conjecture.variants.six : ∃ m, collatzStep^[m] 6 = 1 := ⟨8, by decide⟩

end CollatzConjecture
```

Copy the statement from `OpenConjectures/Statements/`, keep its name, replace `sorry` with a proof.
Import `Mathlib` or `OpenConjectures.Defs` (the definitions the statements use); declare lemmas of
your own under any new names. The project uses Lean's module system (`module` and `public import`),
as Mathlib does.

## Run it

```sh
lake exe cache get                         # Mathlib's prebuilt files, a few minutes
lake build                                 # the pinned statements (each `sorry` warns)
lake env lean Solutions/MyProof.lean       # your file, the quick way
python3 -I checker/check.py pr Solutions/MyProof.lean   # the real check (needs Docker)
python3 -m pytest tests -q
```

## How it is checked

`checker/check.py` builds your file inside a Docker container with no network, a read-only root and
every trusted file mounted read-only (Lean runs code while it elaborates, so a file is never built
outside it), and exports the theorems you named with everything they depend on. Then `lake comparator`,
the judge in Lean's own toolchain, compares that export with the export of the pinned statements,
which is made from the base branch before your file is built. For each name it checks:

- the statement is the same term as the pinned one, every constant it mentions included, so
  redefined notation, a local instance, a shadowing name or a restated definition is refused;
- the proof uses no axiom beyond `propext`, `Quot.sound` and `Classical.choice`, so `sorry`,
  `admit`, a new `axiom`, and `native_decide` or `bv_decide` (which trust compiled code through
  `Lean.ofReduceBool`) are refused. `decide` and `decide +kernel` are fine: the kernel checks them;
- every declaration replays through Lean's kernel, so a proof that only got past the elaborator
  (`debug.skipKernelTC`, a metaprogram calling `addDecl`) is refused.

`tests/cheats/` holds one file per cheat and two honest ones; `main.yml` runs all of them through the
same checker on every push. On a pull request, `check.yml` runs from the base branch
(`pull_request_target`), and `.github/pr_gate.py` takes only new `.lean` files directly in
`Solutions/`: an edit to a pinned statement, the definitions, the toolchain, the lakefile, the
records, the checker or a workflow is refused before anything is built.

The check passes when every theorem your file names verifies and at least one of them was not proved
before.

## Credit and honesty

- A pinned theorem proved here for the first time is a record, credited by name in `RECORDS.json`.
  Priority goes to the earliest pull request (or Thinkpool submission) that carries it.
- `partial` results are mostly known on paper; a proof here is "first formalised here", never "new
  mathematics", unless a maintainer checks the literature and says otherwise.
- A proof of a `conjecture` would be a major result. It would be checked by the kernel like any other,
  and then read by people before anyone calls it a resolution: a statement can be formalised wrong.
  A pinned statement shown to be wrong (a counterexample to a partial result, a hypothesis missing)
  is a finding worth as much as a proof: open an issue.
- Proofs adapted from Formal Conjectures, Mathlib or a paper are welcome when the source is named in
  the file; they are credited as reproduced.

## How to attack it

Which partial results are within reach, the Mathlib API each one leans on, and honest odds for the
conjectures: [SOLVING.md](SOLVING.md). Smaller jobs: [TASKS.md](TASKS.md).

## Work that set no record

A week on Mordell's classes that got five of six is worth keeping: add what you tried, how far it got
and why it stopped to the attempts log. It earns no record, and it saves the next person the same
week. See [ATTEMPTS.md](ATTEMPTS.md).

## Licence and sources

Apache-2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)). The statements of the six conjectures, the
definitions in `OpenConjectures/Defs.lean` and the upstream variants are copied from
[google-deepmind/formal-conjectures](https://github.com/google-deepmind/formal-conjectures)
(Apache-2.0) at commit `f606af1`, where each is tagged `@[category research open]`; the other
variants are this pool's. Lean 4.36.0, Mathlib v4.36.0. Problem status checked 2026-11-28 against
erdosproblems.com (via [teorth/erdosproblems](https://github.com/teorth/erdosproblems)) and the
upstream tags.
