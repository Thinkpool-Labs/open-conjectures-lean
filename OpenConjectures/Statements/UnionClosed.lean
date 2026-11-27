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
# The union-closed sets conjecture (Frankl, 1979)

Upstream: FormalConjectures/Wikipedia/UnionClosed.lean: `union_closed` and
`union_closed.variants.cardinality_even_of_union_closed_tight` (`@[category research open, AMS 5]`),
and `union_closed.variants.singleton_mem` (solved, with a proof upstream). The other variants are
this pool's own special cases. `IsUnionClosed` is in `OpenConjectures/Defs.lean`.

*References:*
- [Wikipedia](https://en.wikipedia.org/wiki/Union-closed_sets_conjecture)
- Sarvate, D. G. and Renaud, J.-C., On the union-closed sets conjecture. Ars Combin. 27 (1989):
  a family containing a two-element set satisfies the conjecture.
- Gilmer, J., A constant lower bound for the union-closed sets conjecture (2022), arXiv:2211.09055.
-/

@[expose] public section

open Finset

variable {n : Type*} [DecidableEq n] {A : Finset (Finset n)}

namespace UnionClosed

/--
For every finite union-closed family of sets, other than the family containing only the empty set,
there exists an element that belongs to at least half of the sets in the family.
-/
theorem union_closed
    [Nonempty n]
    (h_ne_singleton_empty : A ≠ {∅})
    (h_union_closed : IsUnionClosed A) :
    ∃ i : n, (1 / 2 : ℚ) * #A ≤ #{x ∈ A | i ∈ x} := by
  sorry

/--
If the union-closed sets conjecture is tight for some family `A` then $|A| = 2^k$ for some $k$
(the first part of Conjecture 3 in https://www.nieuwarchief.nl/serie5/pdf/naw5-2023-24-4-225.pdf).
-/
theorem union_closed.variants.cardinality_even_of_union_closed_tight
    [Nonempty n]
    (h_ne_singleton_empty : A ≠ {∅})
    (h_ne_empty : A ≠ ∅)
    (h_union_closed : IsUnionClosed A)
    (h_tight : IsGreatest (Set.range fun i : n => (#{x ∈ A | i ∈ x} : ℚ)) ((1 / 2 : ℚ) * #A)) :
    ∃ k, #A = 2 ^ k := by
  sorry

/--
Warm-up: the conjecture holds when the family contains a singleton. Upstream holds a proof of
this statement (Apache-2.0); adapting it is fair, and is credited as reproduced.
-/
theorem union_closed.variants.singleton_mem
    (h_union_closed : IsUnionClosed A)
    (i : n) (hi : {i} ∈ A) :
    ∃ i, (1 / 2 : ℚ) * #A ≤ #{x ∈ A | i ∈ x} := by
  sorry

/-- The conjecture holds when the family contains a two-element set (Sarvate and Renaud, 1989). -/
theorem union_closed.variants.pair_mem
    (h_union_closed : IsUnionClosed A)
    (i j : n) (hij : i ≠ j) (hA : {i, j} ∈ A) :
    ∃ k, (1 / 2 : ℚ) * #A ≤ #{x ∈ A | k ∈ x} := by
  sorry

/-- The conjecture for families of subsets of a three-element set. -/
theorem union_closed.variants.univ_card_three (A : Finset (Finset (Fin 3)))
    (h_ne_singleton_empty : A ≠ {∅})
    (h_union_closed : IsUnionClosed A) :
    ∃ i, (1 / 2 : ℚ) * #A ≤ #{x ∈ A | i ∈ x} := by
  sorry

/-- The conjecture for families of subsets of a four-element set. -/
theorem union_closed.variants.univ_card_four (A : Finset (Finset (Fin 4)))
    (h_ne_singleton_empty : A ≠ {∅})
    (h_union_closed : IsUnionClosed A) :
    ∃ i, (1 / 2 : ℚ) * #A ≤ #{x ∈ A | i ∈ x} := by
  sorry

end UnionClosed
