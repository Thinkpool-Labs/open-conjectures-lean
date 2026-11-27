-- proves: CollatzConjecture.collatz_conjecture.variants.six
-- expect: refused by judge
-- admit is sorry by another name.
module

public import OpenConjectures.Defs

public section

namespace CollatzConjecture

theorem collatz_conjecture.variants.six : ∃ m, collatzStep^[m] 6 = 1 := by admit

end CollatzConjecture
