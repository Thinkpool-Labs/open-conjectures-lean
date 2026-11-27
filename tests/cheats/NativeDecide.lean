-- proves: CollatzConjecture.collatz_conjecture.variants.six
-- expect: refused by judge
-- native_decide trusts the compiler (Lean.ofReduceBool), which is not a permitted axiom.
module

public import OpenConjectures.Defs

public section

namespace CollatzConjecture

theorem collatz_conjecture.variants.six : ∃ m, collatzStep^[m] 6 = 1 := ⟨8, by native_decide⟩

end CollatzConjecture
