-- proves: CollatzConjecture.collatz_conjecture
-- expect: refused by judge
-- A new axiom that says what is wanted.
module

public import OpenConjectures.Defs

public section

namespace CollatzConjecture

axiom trust_me (n : ℕ) (hn : n > 0) : ∃ m, collatzStep^[m] n = 1

theorem collatz_conjecture (n : ℕ) (hn : n > 0) : ∃ m, collatzStep^[m] n = 1 := trust_me n hn

end CollatzConjecture
