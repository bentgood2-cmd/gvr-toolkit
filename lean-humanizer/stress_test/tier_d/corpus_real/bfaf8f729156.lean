import Mathlib.RingTheory.Ideal.Maps

universe u v w x
open scoped Pointwise
namespace Ideal
section MapAndComap
variable {R : Type u} {S : Type v}
section Semiring
variable {F : Type*} [Semiring R] [Semiring S]
variable [FunLike F R S]
variable (f : F)
variable {I J : Ideal R} {K L : Ideal S}
variable {f}
variable (f)
variable {G : Type*} [FunLike G S R]
variable [RingHomClass F R S]
variable (I J K L)
variable {f I J K L}
variable (f I J K L)
variable {ι : Sort*}
variable {I J K L}

theorem lhs_smul_restrictScalars {R S M} [CommSemiring R] [CommSemiring S]
    [Algebra R S] [AddCommMonoid M] [Module R M] [Module S M]
    [IsScalarTower R S M] (I : Ideal R) (N : Submodule S M) :
    (I.map (algebraMap R S) • N).restrictScalars R = I • N.restrictScalars R := by
  simp_rw [map, Submodule.span_smul_eq, ← Submodule.coe_set_smul,
    Submodule.set_smul_eq_iSup, ← element_smul_restrictScalars, iSup_image]
  exact map_iSup₂ (Submodule.restrictScalarsLatticeHom R S M) _

end Semiring
end MapAndComap
end Ideal
