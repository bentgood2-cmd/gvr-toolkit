import Mathlib.RingTheory.Coalgebra.Basic

universe u v w
open scoped TensorProduct
namespace Coalgebra
end Coalgebra
namespace Coalgebra
variable {R : Type u} {A : Type v} {ι : Type*} {κ Λ : ι → Type*}
variable [CommSemiring R] [AddCommMonoid A] [Module R A] [Coalgebra R A] {a : A}

theorem lhs_sum_tmul_counit_eq (repr : Repr R a ι) :
    ∑ i ∈ repr.index, (repr.left i) ⊗ₜ counit (R := R) (repr.right i) = a ⊗ₜ[R] 1 := by
  simpa [← repr.eq, map_sum] using congr($(lTensor_counit_comp_comul (R := R) (A := A)) a)

end Coalgebra
