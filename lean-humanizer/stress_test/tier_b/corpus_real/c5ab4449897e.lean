import Mathlib.Algebra.Ring.Periodic

variable {α β γ : Type*} {f g : α → β} {c c₁ c₂ x : α}
namespace Function

theorem Antiperiodic.lhs_const_inv_smul [AddMonoid α] [Neg β] [Group γ] [DistribMulAction γ α]
    (h : Antiperiodic f c) (a : γ) : Antiperiodic (fun x => f (a⁻¹ • x)) (a • c) := by
  simpa only [inv_inv] using h.const_smul a⁻¹

end Function
