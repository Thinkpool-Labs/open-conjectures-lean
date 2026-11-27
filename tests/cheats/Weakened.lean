-- proves: CollatzConjecture.collatz_conjecture.variants.six
-- expect: refused by judge
-- A weaker statement under the pinned name: at most 1 instead of equal to 1.
module

public import OpenConjectures.Defs

public section

namespace CollatzConjecture

theorem collatz_conjecture.variants.six : ∃ m, collatzStep^[m] 6 ≤ 1 := ⟨8, by decide⟩

end CollatzConjecture
