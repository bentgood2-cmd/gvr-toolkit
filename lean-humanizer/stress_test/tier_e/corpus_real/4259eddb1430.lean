import Mathlib.LinearAlgebra.Projectivization.Constructions

variable {F : Type*} [Field F] {m : Type*} [Fintype m]
namespace Projectivization
open scoped LinearAlgebra.Projectivization
section DotProduct

theorem lhs_exists_not_self_orthogonal (v : ℙ F (m → F)) : ∃ w, ¬ orthogonal v w := by
  induction v with | h v hv =>
  rw [ne_eq, ← dotProduct_eq_zero_iff, not_forall] at hv
  obtain ⟨w, hw⟩ := hv
  exact ⟨mk F w fun h ↦ hw (by rw [h, dotProduct_zero]), hw⟩

end DotProduct
end Projectivization
