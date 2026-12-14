import Mathlib.ModelTheory.Arithmetic.Presburger.Definability

variable {α : Type*} {s : Set (α → ℕ)} {A : Set ℕ}
open Set FirstOrder Language
namespace FirstOrder.Language.presburger
variable [Finite α]

theorem lhs_definable₁_iff_ultimately_periodic {s : Set ℕ} :
    A.Definable₁ presburger s ↔ ∃ k, ∃ p > 0, ∀ x ≥ k, x ∈ s ↔ x + p ∈ s := by
  rw [Definable₁, definable_iff_isSemilinearSet,
    ← isSemilinearSet_image_iff (LinearEquiv.funUnique (Fin 1) ℕ ℕ), ← preimage_ofPred_eq]
  simp only [LinearEquiv.funUnique_apply, Function.eval, Fin.default_eq_zero, ofPred_mem_eq]
  rw [image_preimage_eq s fun x => ⟨![x], rfl⟩, Nat.isSemilinearSet_iff_ultimately_periodic]

end FirstOrder.Language.presburger
