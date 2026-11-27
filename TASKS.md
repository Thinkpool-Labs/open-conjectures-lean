# Tasks

## Warmup
- `CollatzConjecture.collatz_conjecture.variants.six` and `…twenty_seven`: get a file through the
  check. Six closes with `⟨8, by decide⟩`; 27 takes 111 steps.
- `Erdos242.erdos_242.variants.five`: 4/5 = 1/2 + 1/4 + 1/20.
- `PerfectNumbers.odd_perfect_number_conjecture.variants.twenty_eight`: 28 is perfect.
- `LonelyRunnerConjecture.lonely_runner_conjecture.variants.one`: one runner, nobody to be near.
- `UnionClosed.union_closed.variants.singleton_mem`: adapt the proof in Formal Conjectures (name it).

## Solid
- **Erdős–Straus by residue class.** `even`, `mod_four_eq_three`, `mod_three_eq_two`: one identity
  each. Then `le_two_hundred` (generated cases) and the big one, `mordell`.
- **Odd perfect numbers.** `not_prime_pow`, then `three_prime_factors` (the abundancy bound), then
  `not_dvd_105` and `four_prime_factors`.
- **Union-closed.** `pair_mem` (Sarvate and Renaud), `univ_card_three` (kernel-checked search).
- **Lonely runner with two runners**, then three: most of the work is the metric on `UnitAddCircle`.
- **Graceful stars and paths.**
- **Collatz.** `pow_two`, `mod_four_eq_one`, and `le_thousand` without `native_decide`.

## Hard
- `UnionClosed.union_closed.variants.univ_card_four`: 2¹⁶ families; needs a certificate, not brute force.
- `LonelyRunnerConjecture.lonely_runner_conjecture.variants.four`.
- `GracefulLabeling.graceful_tree_conjecture.variants.card_le_eight`: over every vertex type.

## The conjectures
- Erdős–Straus, Schinzel's generalisation, Collatz (two forms), odd perfect numbers, union-closed
  sets and its tight case, the lonely runner, graceful trees. A proof would be a paper.

## Statements and checker
- Audit a pinned statement against its source: a missing hypothesis or an off-by-one is a finding.
  Upstream fixes go to Formal Conjectures too.
- Propose a new partial result to pin (an issue with the Lean statement and a reference).
- Run the judge with `--paranoid` (every external kernel in the toolchain) and report the cost.
