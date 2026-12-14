import Mathlib.LinearAlgebra.ExteriorAlgebra.Basic

universe u1 u2 u3 u4 u5
variable (R : Type u1) [CommRing R]
variable (M : Type u2) [AddCommGroup M] [Module R M]
namespace ExteriorAlgebra
variable {M}
section exteriorPower
variable (n : ℕ) (M : Type u2) [AddCommGroup M] [Module R M]
end exteriorPower
variable {R}
section
variable {A : Type*} [Semiring A] [Algebra R A]
variable (R)
variable {R}
variable (M)
variable {M}

theorem lhs_ι_eq_algebraMap_iff (x : M) (r : R) : ι R x = algebraMap R _ r ↔ x = 0 ∧ r = 0 := by
  refine ⟨fun h => ?_, ?_⟩
  · let : Module Rᵐᵒᵖ M := Module.compHom _ ((RingHom.id R).fromOpposite mul_comm)
    have : IsCentralScalar R M := ⟨fun r m => rfl⟩
    have hf0 : toTrivSqZeroExt (ι R x) = (0, x) := toTrivSqZeroExt_ι _
    rw [h, AlgHom.commutes] at hf0
    have : r = 0 ∧ 0 = x := Prod.ext_iff.1 hf0
    exact this.symm.imp_left Eq.symm
  · rintro ⟨rfl, rfl⟩
    rw [map_zero, map_zero]

end
end ExteriorAlgebra
