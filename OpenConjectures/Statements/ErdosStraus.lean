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
# The Erdős–Straus conjecture (Erdős Problem 242)

Upstream: FormalConjectures/ErdosProblems/242.lean (`@[category research open, AMS 11]`).
The variants after the first two are this pool's own special cases and partial results.

*References:*
- [erdosproblems.com/242](https://www.erdosproblems.com/242)
- [Si56] Sierpiński, W., Sur les décompositions de nombres rationnels en fractions primaires.
  Mathesis (1956), 16--32.
- [Mo67] Mordell, L. J., Diophantine equations (1969), on the residues modulo 840.
-/

@[expose] public section

namespace Erdos242

/--
For every $n>2$ there exist distinct integers $1 ≤ x < y < z$
such that $\frac 4 n = \frac 1 x + \frac 1 y + \frac 1 z$.
-/
theorem erdos_242 (n : ℕ) (hn : 2 < n) :
    ∃ x y z : ℕ, 1 ≤ x ∧ x < y ∧ y < z ∧
      (4 / n : ℚ) = 1 / x + 1 / y + 1 / z := by
  sorry

/--
Schinzel conjectured (see [Si56]) the generalisation that, for any fixed $a$, if $n$ is sufficiently
large in terms of $a$ then there exist distinct integers $1\leq x < y < z$ such that
$\frac{a}{n} = \frac{1}{x}+\frac{1}{y}+\frac{1}{z}.$
-/
theorem erdos_242.variants.schinzel_generalization
    (a : ℕ) (ha : 0 < a) :
    ∀ᶠ (n : ℕ) in Filter.atTop, ∃ x y z : ℕ, 1 ≤ x ∧ x < y ∧ y < z ∧
      (a / n : ℚ) = 1 / x + 1 / y + 1 / z := by
  sorry

/-- Warm-up: the case $n = 5$. -/
theorem erdos_242.variants.five :
    ∃ x y z : ℕ, 1 ≤ x ∧ x < y ∧ y < z ∧
      (4 / 5 : ℚ) = 1 / x + 1 / y + 1 / z := by
  sorry

/-- Every even $n > 2$. -/
theorem erdos_242.variants.even (n : ℕ) (hn : 2 < n) (he : Even n) :
    ∃ x y z : ℕ, 1 ≤ x ∧ x < y ∧ y < z ∧
      (4 / n : ℚ) = 1 / x + 1 / y + 1 / z := by
  sorry

/-- Every $n \equiv 3 \pmod 4$. -/
theorem erdos_242.variants.mod_four_eq_three (n : ℕ) (hn : 2 < n) (h : n % 4 = 3) :
    ∃ x y z : ℕ, 1 ≤ x ∧ x < y ∧ y < z ∧
      (4 / n : ℚ) = 1 / x + 1 / y + 1 / z := by
  sorry

/-- Every $n \equiv 2 \pmod 3$. -/
theorem erdos_242.variants.mod_three_eq_two (n : ℕ) (hn : 2 < n) (h : n % 3 = 2) :
    ∃ x y z : ℕ, 1 ≤ x ∧ x < y ∧ y < z ∧
      (4 / n : ℚ) = 1 / x + 1 / y + 1 / z := by
  sorry

/-- Every $n$ with $2 < n \le 200$: a finite check, each case with its own witnesses. -/
theorem erdos_242.variants.le_two_hundred (n : ℕ) (hn : 2 < n) (h : n ≤ 200) :
    ∃ x y z : ℕ, 1 ≤ x ∧ x < y ∧ y < z ∧
      (4 / n : ℚ) = 1 / x + 1 / y + 1 / z := by
  sorry

/--
Mordell's theorem: the conjecture holds for every $n$ outside the six residue classes
$1, 121, 169, 289, 361, 529 \pmod{840}$ (the quadratic residues the classical identities miss).
-/
theorem erdos_242.variants.mordell (n : ℕ) (hn : 2 < n)
    (h : n % 840 ∉ ({1, 121, 169, 289, 361, 529} : Finset ℕ)) :
    ∃ x y z : ℕ, 1 ≤ x ∧ x < y ∧ y < z ∧
      (4 / n : ℚ) = 1 / x + 1 / y + 1 / z := by
  sorry

end Erdos242
