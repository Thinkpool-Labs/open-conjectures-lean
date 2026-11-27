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
# Odd perfect numbers

Upstream: FormalConjectures/Wikipedia/PerfectNumbers.lean, `odd_perfect_number_conjecture`
(`@[category research open, AMS 11]`). The variants are this pool's own partial results: classical
facts about a hypothetical odd perfect number, each a step towards the known bounds (at least 10
distinct prime factors, Nielsen 2015; greater than $10^{1500}$, Ochem and Rao 2012).

*References:*
- [Wikipedia](https://en.wikipedia.org/wiki/Perfect_number#Odd_perfect_numbers)
- Nielsen, P. P., Odd perfect numbers, Diophantine equations, and upper bounds. Math. Comp. (2015).
-/

@[expose] public section

namespace PerfectNumbers

open Nat

/--
**Odd Perfect Number Conjecture.**
The Odd Perfect Number Conjecture states that all perfect numbers are even.
-/
theorem odd_perfect_number_conjecture (n : ℕ) (hn : Perfect n) : Even n := by
  sorry

/-- Warm-up: 28 is perfect. -/
theorem odd_perfect_number_conjecture.variants.twenty_eight : Perfect 28 := by
  sorry

/-- An odd perfect number is not a prime power. -/
theorem odd_perfect_number_conjecture.variants.not_prime_pow (n : ℕ) (hn : Odd n)
    (hp : Perfect n) : ¬ IsPrimePow n := by
  sorry

/-- An odd perfect number has at least three distinct prime factors. -/
theorem odd_perfect_number_conjecture.variants.three_prime_factors (n : ℕ) (hn : Odd n)
    (hp : Perfect n) : 3 ≤ n.primeFactors.card := by
  sorry

/-- An odd perfect number has at least four distinct prime factors. -/
theorem odd_perfect_number_conjecture.variants.four_prime_factors (n : ℕ) (hn : Odd n)
    (hp : Perfect n) : 4 ≤ n.primeFactors.card := by
  sorry

/-- An odd perfect number is not divisible by 105 (Sylvester). -/
theorem odd_perfect_number_conjecture.variants.not_dvd_105 (n : ℕ) (hn : Odd n)
    (hp : Perfect n) : ¬ 105 ∣ n := by
  sorry

end PerfectNumbers
