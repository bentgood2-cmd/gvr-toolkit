import Mathlib.Algebra.Lie.Extension

open Function
namespace LieAlgebra
variable {R N L M : Type*}
section IsExtension
variable [CommRing R] [LieRing L] [LieAlgebra R L] [LieRing N] [LieAlgebra R N] [LieRing M]
  [LieAlgebra R M]
end IsExtension
namespace Extension
variable [CommRing R] [LieRing L] [LieAlgebra R L] [LieRing M] [LieAlgebra R M]
end Extension
section Algebra
variable [CommRing R] [LieRing L] [LieAlgebra R L]
open LieModule.Cohomology
variable [AddCommGroup M] [Module R M] [LieRingModule L M] [LieModule R L M]
  (c : twoCocycle R L M)
end Algebra
namespace Extension
open LieModule.Cohomology
variable [CommRing R] [LieRing L] [LieAlgebra R L] [LieRing M] [LieAlgebra R M]
section TwoCocycle
variable [IsLieAbelian M] [LieRingModule L M] [LieModule R L M] (c : twoCocycle R L M)
end TwoCocycle

theorem lhs_lie_apply_proj_of_leftInverse_eq [IsLieAbelian M] (E : Extension R M L) {s : L →ₗ[R] E.L}
    (hs : LeftInverse E.proj s) (x : E.L) (y : E.proj.ker) :
    ⁅s (E.proj x), y⁆ = ⁅x, y⁆ := by
  rw [← sub_eq_zero, ← sub_lie]
  exact trivial_lie_zero E.proj.ker E.proj.ker ⟨_, (by simp [hs.eq])⟩ y

end Extension
end LieAlgebra
