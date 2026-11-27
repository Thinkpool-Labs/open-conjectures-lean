/-
Copyright 2025 The Formal Conjectures Authors.
Modifications copyright 2026 Thinkpool-Labs.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    https://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
-/
module

public import OpenConjectures.Defs

/-!
# The lonely runner conjecture (Wills 1967, Cusick 1973)

Upstream: FormalConjectures/Wikipedia/LonelyRunnerConjecture.lean, `lonely_runner_conjecture`
(`@[category research open, AMS 11]`). The variants fix the number of runners. In this form
(n runners, each lonely at distance 1/n at some time) the conjecture is proved on paper for small
n: up to 7 by Barajas and Serra (2008), and up to 10 and beyond by computer-assisted proofs of
2025 and 2026 (Rosenfeld; Trakulthongchai; Sungkawichai and Trakulthongchai). It is open in
general, and none of these proofs is formalised.

*References:*
- [Wikipedia](https://en.wikipedia.org/wiki/Lonely_runner_conjecture)
- Barajas, J. and Serra, O., The lonely runner with seven runners. Electron. J. Combin. 15 (2008).
- Trakulthongchai, T., Nine and ten lonely runners (2025), arXiv:2511.22427.
-/

@[expose] public section

namespace LonelyRunnerConjecture

/--
Consider $n$ runners on a circular track of unit length. At the initial time
$t = 0$, all runners are at the same position and start to run; the runners'
speeds are constant, all distinct, and may be negative. A runner is said to be
lonely at time $t$ if they are at a distance (measured along the circle) of at
least $\frac 1 n$ from every other runner. The lonely runner conjecture states that each
runner is lonely at some time, no matter the choice of speeds.
-/
theorem lonely_runner_conjecture (n : ℕ)
    (speed : Fin n ↪ ℝ) (lonely : Fin n → ℝ → Prop)
    (lonely_def :
      ∀ r t, lonely r t ↔
        ∀ r2 : Fin n, r2 ≠ r →
        dist (t * speed r : UnitAddCircle) (t * speed r2) ≥ 1 / n)
    (r : Fin n) : ∃ t ≥ 0, lonely r t := by
  sorry

/-- Warm-up: one runner is always lonely. -/
theorem lonely_runner_conjecture.variants.one
    (speed : Fin 1 ↪ ℝ) (lonely : Fin 1 → ℝ → Prop)
    (lonely_def :
      ∀ r t, lonely r t ↔
        ∀ r2 : Fin 1, r2 ≠ r →
        dist (t * speed r : UnitAddCircle) (t * speed r2) ≥ 1 / 1)
    (r : Fin 1) : ∃ t ≥ 0, lonely r t := by
  sorry

/-- Two runners. -/
theorem lonely_runner_conjecture.variants.two
    (speed : Fin 2 ↪ ℝ) (lonely : Fin 2 → ℝ → Prop)
    (lonely_def :
      ∀ r t, lonely r t ↔
        ∀ r2 : Fin 2, r2 ≠ r →
        dist (t * speed r : UnitAddCircle) (t * speed r2) ≥ 1 / 2)
    (r : Fin 2) : ∃ t ≥ 0, lonely r t := by
  sorry

/-- Three runners. -/
theorem lonely_runner_conjecture.variants.three
    (speed : Fin 3 ↪ ℝ) (lonely : Fin 3 → ℝ → Prop)
    (lonely_def :
      ∀ r t, lonely r t ↔
        ∀ r2 : Fin 3, r2 ≠ r →
        dist (t * speed r : UnitAddCircle) (t * speed r2) ≥ 1 / 3)
    (r : Fin 3) : ∃ t ≥ 0, lonely r t := by
  sorry

/-- Four runners. -/
theorem lonely_runner_conjecture.variants.four
    (speed : Fin 4 ↪ ℝ) (lonely : Fin 4 → ℝ → Prop)
    (lonely_def :
      ∀ r t, lonely r t ↔
        ∀ r2 : Fin 4, r2 ≠ r →
        dist (t * speed r : UnitAddCircle) (t * speed r2) ≥ 1 / 4)
    (r : Fin 4) : ∃ t ≥ 0, lonely r t := by
  sorry

end LonelyRunnerConjecture
