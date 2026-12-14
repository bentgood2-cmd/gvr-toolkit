import Mathlib.Order.Bounds.Basic

open Function Set
open OrderDual (toDual ofDual)
variable {α β γ : Type*} {ι : Sort*}
section
variable [Preorder α] {s t u : Set α} {a b : α}

theorem lhs_bddAbove_iff_exists_ge [SemilatticeSup γ] {s : Set γ} (x₀ : γ) :
    BddAbove s ↔ ∃ x, x₀ ≤ x ∧ ∀ y ∈ s, y ≤ x := by
  rw [bddAbove_def, exists_ge_and_iff_exists]
  exact Monotone.ball fun x _ => monotone_le

end
