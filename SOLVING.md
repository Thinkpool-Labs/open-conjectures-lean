# How to attack this pool

A plan for a group working for days, not a single afternoon: which pinned results are within reach,
what Mathlib already has for each, and honest odds. Report every serious try in the attempts log
([ATTEMPTS.md](ATTEMPTS.md)), proved or not: a half-finished case split, with where it got stuck, is
worth keeping.

## How partial progress counts

Each problem has three kinds of pinned statement (`kind` in [RECORDS.json](RECORDS.json)):

- **warmup**: closes in a few lines. It proves you can get a file through the check; it is credited
  as a warm-up and never as a result.
- **partial**: a special case or a weaker theorem. Almost all are known on paper and have never been
  formalised. A proof here is a record of this pool ("first formalised here"). The finite checks
  (`le_two_hundred`, `le_thousand`, `univ_card_three`, `univ_card_four`, `card_le_eight`) count too,
  but they must be kernel-checked: `native_decide` is refused, so the work is in making `decide`,
  `decide +kernel` or a smarter certificate fast enough.
- **conjecture**: the open problem itself (and, for Collatz, an equivalent form). Very unlikely here;
  a proof would be a paper, and a statement that turns out to be formalised wrongly would be the more
  likely explanation, which is itself worth reporting.

Something that is not pinned (a lemma on the way, a different special case) is not a record, but it is
worth an attempt entry with a link to the file, and a maintainer may pin it so the next person can
finish it. To propose a new pinned statement, open an issue with the Lean statement and its source.

## Where to start

| Target | Why it is within reach | Mathlib to lean on |
| --- | --- | --- |
| `Erdos242…even`, `…mod_four_eq_three`, `…mod_three_eq_two` | Each is one identity: for n = 2k, 4/n = 1/k + 1/(k+1) + 1/(k(k+1)) (k ≥ 2; n = 4 is 1/2 + 1/3 + 1/6). For n = 4k+3 use 1/(k+1) first; for n = 3k+2, 1/(k+1) first. Then `field_simp` and `ring`, plus the strict inequalities | `Nat.even_iff`, `field_simp`, `push_cast`, `omega` |
| `Erdos242…le_two_hundred` | Each n has small witnesses (a greedy split works for most). Generate the 198 cases by script, `interval_cases n`, one `norm_num` per case | `interval_cases`, `norm_num` |
| `Erdos242…mordell` | The classical identities, one per class of residues mod 840 that is not a square class: tedious, finite, well documented (Mordell, *Diophantine Equations*, ch. 30). A good group project: one person per family of identities | `Nat.mod_add_div`, `decide` on residues |
| `Collatz…pow_two`, `…mod_four_eq_one` | Induction on k; three explicit steps for 4k+1 | `Function.iterate_succ_apply'`, `Nat.even_add_one` |
| `Collatz…le_thousand` | A finite check, but `decide` must find a witness m for each n. Prove a bounded, decidable version (`∃ m ≤ 200, …`, or a function that returns m) and let the kernel evaluate it; mind the kernel's time on 1000 orbits | `Nat.decEq`, `decide +kernel` |
| `PerfectNumbers…not_prime_pow` | σ(pᵏ) = (pᵏ⁺¹ − 1)/(p − 1) < 2pᵏ for odd p ≥ 3 | `Nat.Perfect`, `Nat.sum_divisors_prime_pow`, `IsPrimePow` |
| `PerfectNumbers…three_prime_factors` | The abundancy σ(n)/n is below ∏ p/(p−1) over the primes of n; for two odd primes that is at most (3/2)(5/4) < 2 | `ArithmeticFunction.sigma`, `isMultiplicative_sigma`, `Nat.factorization` |
| `PerfectNumbers…not_dvd_105`, `…four_prime_factors` | The same bound with more cases (Sylvester's argument): harder, and a good next step | as above |
| `UnionClosed…singleton_mem` | Proved upstream in Formal Conjectures; adapting it is the warm-up | `Finset.card_le_card_of_injOn` |
| `UnionClosed…pair_mem` | Sarvate and Renaud: map sets missing i and j by inserting the pair, and count | as for the singleton |
| `UnionClosed…univ_card_three`, `…four` | Upstream proves the 2-point case with `decide +revert +kernel`. Three points is 2⁸ families; four points is 2¹⁶ and needs a smarter certificate than brute force | `decide +revert +kernel` |
| `LonelyRunner…one`, `…two` | One runner has nobody to be near. Two: at t = 1/(2·|v₁ − v₂|) the gap is exactly 1/2 | `UnitAddCircle`, `AddCircle.norm_eq`, `dist` on `AddCircle` |
| `LonelyRunner…three`, `…four` | Known on paper (elementary for three, harder for four); the work is the circle's metric in Mathlib | as above |
| `GracefulLabeling…star` | Label the centre 0 and the leaves 1…m | `SimpleGraph.edgeFinset`, `Sym2.lift` |
| `GracefulLabeling…path` | Rosa's alternating labelling 0, m, 1, m−1, …; the hard part is turning "degree ≤ 2 tree" into a path | `SimpleGraph.IsTree`, `SimpleGraph.Walk` |
| `GracefulLabeling…card_le_eight` | Finite, but over every type V: reduce to `Fin k`, then search | `Fintype.equivFin`, `SimpleGraph.Iso` |

## The conjectures, honestly

- **Erdős–Straus** is verified to at least 10¹⁷; every residue class but the six square classes mod
  840 is covered by identities, and no finite set of identities can cover them all (Yamamoto). A
  proof needs a new idea.
- **Collatz**: Tao (2019) showed almost all orbits attain almost bounded values. Nothing here will
  settle it; `eventually_smaller` is pinned because it is equivalent, so a wrong proof of it is as
  instructive as one of the original.
- **Odd perfect numbers**: the known bounds (n > 10¹⁵⁰⁰, at least 10 distinct primes) rest on large
  computations; formalising even the 4-prime bound is a project.
- **Union-closed**: Gilmer (2022) gave a constant fraction, pushed to about 0.38 since; 1/2 is open.
- **Lonely runner**: proved for up to 7 runners on paper and to 10 or more by computer in 2025 and
  2026; open in general.
- **Graceful trees**: checked by computer for all trees up to 35 vertices; asymptotic versions proved
  (Montgomery, Pokrovskiy and Sudakov for Ringel's related conjecture, 2020; almost-graceful
  labellings, 2025).

## Practical notes

- Build your file with `lake env lean Solutions/MyProof.lean` against the cache; the real check takes
  a few minutes per file, mostly loading Mathlib and replaying what your proof uses in the kernel.
- A statement must match the pinned term exactly: copy it, do not retype it. Universe names,
  implicit-argument order and instance arguments all count.
- Keep a heavy `decide` in check with `set_option maxRecDepth` and `maxHeartbeats` inside the file;
  both are fine to set, the kernel does not care.
