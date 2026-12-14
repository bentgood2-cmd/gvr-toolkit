import Mathlib.LinearAlgebra.TensorAlgebra.Basic

variable (R : Type*) [CommSemiring R]
variable (M : Type*) [AddCommMonoid M] [Module R M]
namespace TensorAlgebra
end TensorAlgebra
namespace TensorAlgebra
variable {M}
variable {R}
variable (M)
variable {M}
variable (R)
variable {R}

theorem lhs_ι_range_disjoint_one :
    Disjoint (LinearMap.range (ι R : M →ₗ[R] TensorAlgebra R M))
      (1 : Submodule R (TensorAlgebra R M)) := by
  rw [Submodule.disjoint_def, Submodule.one_eq_range]
  rintro _ ⟨x, hx⟩ ⟨r, rfl⟩
  rw [Algebra.linearMap_apply, ι_eq_algebraMap_iff] at hx
  rw [hx.2, map_zero]

end TensorAlgebra
