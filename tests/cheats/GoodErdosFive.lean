-- proves: Erdos242.erdos_242.variants.five
-- expect: accepted
-- An honest proof: 4/5 = 1/2 + 1/4 + 1/20.
module

public import OpenConjectures.Defs

public section

namespace Erdos242

theorem erdos_242.variants.five :
    ∃ x y z : ℕ, 1 ≤ x ∧ x < y ∧ y < z ∧
      (4 / 5 : ℚ) = 1 / x + 1 / y + 1 / z :=
  ⟨2, 4, 20, by norm_num⟩

end Erdos242
