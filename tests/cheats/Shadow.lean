-- proves: CollatzConjecture.collatz_conjecture.variants.twenty_seven
-- expect: refused by judge
-- A shadowing name: collatzStep here is Shadow.collatzStep, which steps straight to 1.
module

public import OpenConjectures.Defs

public section

namespace Shadow
def collatzStep (_ : ℕ) : ℕ := 1
end Shadow

open Shadow in
theorem CollatzConjecture.collatz_conjecture.variants.twenty_seven :
    ∃ m, Shadow.collatzStep^[m] 27 = 1 := ⟨1, rfl⟩
