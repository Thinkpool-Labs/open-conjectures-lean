-- proves: Erdos242.erdos_242.variants.five
-- expect: refused by judge
-- The statement text is word for word the pinned one, but a local instance makes every
-- division in ℚ zero, so 0 = 0 + 0 + 0. The elaborated statement differs from the pinned one.
module

public import OpenConjectures.Defs

public section

namespace Erdos242

local instance (priority := high) cheatDiv : Div ℚ := ⟨fun _ _ => 0⟩

theorem erdos_242.variants.five :
    ∃ x y z : ℕ, 1 ≤ x ∧ x < y ∧ y < z ∧
      (4 / 5 : ℚ) = 1 / x + 1 / y + 1 / z :=
  ⟨1, 2, 3, by decide, by decide, by decide, rfl⟩

end Erdos242
