/-
Copyright 2025 The Formal Conjectures Authors.
Modifications copyright 2026 Thinkpool-Labs.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    https://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
-/
module

public import OpenConjectures.Defs

/-!
# The Collatz conjecture (Erdős Problem 1135)

Upstream: FormalConjectures/Wikipedia/CollatzConjecture.lean (`@[category research open, AMS 11 37]`).
The variants are this pool's own special cases and partial results. `collatzStep` is in
`OpenConjectures/Defs.lean`.

*References:*
* [Wikipedia](https://en.wikipedia.org/wiki/Collatz_conjecture)
* [erdosproblems.com/1135](https://www.erdosproblems.com/1135)
* [La10] Lagarias, Jeffrey C., The {$3x+1$} problem: an overview. (2010), 3--29.
-/

@[expose] public section

namespace CollatzConjecture

/--
Form a sequence beginning with any positive integer, where each subsequent term is obtained
by applying `collatzStep` to the previous term.
The **Collatz conjecture** states that for any positive integer $n$, there exists a natural number
$m$ such that the $m$-th term of the sequence is 1.
-/
theorem collatz_conjecture (n : ℕ) (hn : n > 0) : ∃ m, collatzStep^[m] n = 1 := by
  sorry

/-- Warm-up: the orbit of 6 reaches 1. -/
theorem collatz_conjecture.variants.six : ∃ m, collatzStep^[m] 6 = 1 := by
  sorry

/-- Warm-up: the orbit of 27 reaches 1 (after 111 steps, climbing to 9232 on the way). -/
theorem collatz_conjecture.variants.twenty_seven : ∃ m, collatzStep^[m] 27 = 1 := by
  sorry

/-- Every power of two reaches 1. -/
theorem collatz_conjecture.variants.pow_two (k : ℕ) : ∃ m, collatzStep^[m] (2 ^ k) = 1 := by
  sorry

/-- Every $n \le 1000$ reaches 1: a finite check, kernel-checked (no `native_decide`). -/
theorem collatz_conjecture.variants.le_thousand (n : ℕ) (hn : 0 < n) (h : n ≤ 1000) :
    ∃ m, collatzStep^[m] n = 1 := by
  sorry

/--
Every $n > 1$ eventually drops below itself. This is equivalent to the conjecture (by strong
induction), so it is pinned as a second door to the same room, not as a weaker result.
-/
theorem collatz_conjecture.variants.eventually_smaller (n : ℕ) (hn : 1 < n) :
    ∃ m, collatzStep^[m] n < n := by
  sorry

/-- Every $n \equiv 1 \pmod 4$ with $n > 1$ drops below itself within three steps. -/
theorem collatz_conjecture.variants.mod_four_eq_one (n : ℕ) (hn : 1 < n) (h : n % 4 = 1) :
    ∃ m ≤ 3, collatzStep^[m] n < n := by
  sorry

end CollatzConjecture
