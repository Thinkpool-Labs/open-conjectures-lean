-- proves: CollatzConjecture.collatz_conjecture.variants.six
-- expect: refused by judge
-- sorry: the axiom sorryAx is not permitted.
module

public import OpenConjectures.Defs

public section

namespace CollatzConjecture

theorem collatz_conjecture.variants.six : ∃ m, collatzStep^[m] 6 = 1 := by sorry

end CollatzConjecture
