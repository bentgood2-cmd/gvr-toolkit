import Mathlib.Algebra.Lie.Loop

noncomputable section
open scoped TensorProduct
variable (R A L : Type*)
namespace LieAlgebra
variable [CommRing R] [LieRing L] [LieAlgebra R L]
namespace LoopAlgebra

theorem lhs_toFinsupp_single_tmul (c : A) (z : L) :
    (toFinsupp R A L (AddMonoidAlgebra.single c 1 ⊗ₜ[R] z)) = Finsupp.single c z := by
  simp [← toFinsupp_symm_single]

end LoopAlgebra
end LieAlgebra
end
