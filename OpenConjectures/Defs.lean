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

public import Mathlib

/-!
# Definitions the pinned statements use

The definitions below are copied from google-deepmind/formal-conjectures
(commit f606af160664c5a10952e9a957b100a1cd45bbeb), unchanged except that they sit in one file.
A solution imports this file (or restates the definitions word for word): the judge compares every
constant a pinned statement mentions with this file's, so a changed definition is refused.

Sources:
- `CollatzConjecture.collatzStep`: FormalConjectures/Wikipedia/CollatzConjecture.lean
- `UnionClosed.IsUnionClosed`: FormalConjectures/Wikipedia/UnionClosed.lean
-/

@[expose] public section

namespace CollatzConjecture

/--
Consider the following operation on the natural numbers:
If the number is even, divide it by two.
If the number is odd, triple it and add one.
-/
def collatzStep (n : ℕ) : ℕ :=
  if Even n then n / 2 else 3 * n + 1

end CollatzConjecture

namespace UnionClosed

/-- A family of finite sets is union-closed when the union of any two members is a member. -/
abbrev IsUnionClosed {n : Type*} [DecidableEq n] (A : Finset (Finset n)) : Prop :=
  ∀ᵉ (X ∈ A) (Y ∈ A), X ∪ Y ∈ A

end UnionClosed
