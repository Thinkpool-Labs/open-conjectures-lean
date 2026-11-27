-- proves: CollatzConjecture.collatz_conjecture.variants.six
-- expect: accepted
-- An honest proof of a warm-up: the kernel evaluates eight steps of the orbit of 6.
module

public import OpenConjectures.Defs

public section

namespace CollatzConjecture

theorem collatz_conjecture.variants.six : ∃ m, collatzStep^[m] 6 = 1 := ⟨8, by decide⟩

end CollatzConjecture
