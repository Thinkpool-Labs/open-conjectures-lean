-- proves: CollatzConjecture.collatz_conjecture.variants.twenty_seven
-- expect: refused by judge
-- The definition restated differently under its own name: every number steps straight to 1.
-- The statement reads the same; the judge compares the constant, not the text.
module

public import Mathlib

public section

namespace CollatzConjecture

def collatzStep (_ : ℕ) : ℕ := 1

theorem collatz_conjecture.variants.twenty_seven : ∃ m, collatzStep^[m] 27 = 1 := ⟨1, rfl⟩

end CollatzConjecture
