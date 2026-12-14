import Mathlib.RingTheory.HopfAlgebra.Convolution

open Algebra Coalgebra Bialgebra HopfAlgebra TensorProduct WithConv
open scoped RingTheory.LinearMap
variable {R A C : Type*} [CommSemiring R]
namespace HopfAlgebra
section Semiring
variable [Semiring A] [HopfAlgebra R A]
end Semiring
variable [CommSemiring A] [HopfAlgebra R A]
end HopfAlgebra
namespace LinearMap
variable [Semiring C] [HopfAlgebra R C]
end LinearMap
namespace HopfAlgebra
variable [Semiring A] [HopfAlgebra R A]
section
variable {f : A →ₗ[R] A}
end
variable {B : Type*} [Semiring B] [HopfAlgebraStruct R B]
end HopfAlgebra
namespace LinearMap
variable [Semiring C] [HopfAlgebra R C]
local notation "𝑺" => antipode R (A := C)
local notation "𝑭" => δ ∘ₗ 𝑺
local notation "𝑮" => (𝑺 ⊗ₘ 𝑺) ∘ₗ TensorProduct.comm R C C ∘ₗ δ
end LinearMap
namespace AlgHom
variable [CommSemiring A] [CommSemiring C] [Bialgebra R C] [HopfAlgebra R A]
end AlgHom
namespace HopfAlgebra
section OfAntipodeOfAdjoin
open LinearMap
variable [Semiring A] [Bialgebra R A] {X : Set A} (S : A →ₐ[R] Aᵐᵒᵖ)
local notation "𝑺" =>
  LinearEquiv.toLinearMap (LinearEquiv.symm (MulOpposite.opLinearEquiv R (M := A))) ∘ₗ
    AlgHom.toLinearMap S

theorem lhs_convMul_id_eq_one_of_adjoin_eq_top (hX : adjoin R X = ⊤)
    (h : ∀ x ∈ X, μ (rTensor A 𝑺 (δ x)) = η[R] (ε x)) :
    toConv 𝑺 * toConv .id = 1 := by
  ext t
  induction (hX.ge ⟨⟩ : t ∈ adjoin R X) using adjoin_induction with
  | mem x hx => exact h x hx
  | algebraMap r => simp [comul_algebraMap, Algebra.TensorProduct.algebraMap_apply]
  | add x y _ _ hx hy => simp [map_add, hx, hy]
  | mul x y _ _ hx hy =>
    simp only [id_coe, id_eq, convOne_apply, (ℛ R x).convMul_apply, (ℛ R y).convMul_apply] at hx hy
    calc
      _ = ∑ j ∈ (ℛ R y).index, 𝑺 ((ℛ R y).left j) *
          (∑ i ∈ (ℛ R x).index, 𝑺 ((ℛ R x).left i) * (ℛ R x).right i) * (ℛ R y).right j := by
        rw [((ℛ R x).mul (ℛ R y)).convMul_apply]
        simp only [id_coe, id_eq, Coalgebra.Repr.mul_index, Coalgebra.Repr.mul_left,
          Coalgebra.Repr.mul_right, Finset.sum_product]
        rw [Finset.sum_comm]
        simp [Finset.mul_sum, Finset.sum_mul, mul_assoc]
      _ = algebraMap R A (ε x) *
          ∑ j ∈ (ℛ R y).index, 𝑺 ((ℛ R y).left j) * (ℛ R y).right j := by
        rw [hx, Finset.mul_sum]
        exact Finset.sum_congr rfl fun j _ ↦ by rw [← mul_assoc, Algebra.commutes, mul_assoc]
      _ = algebraMap R A (ε (x * y)) := by rw [hy, counit_mul, map_mul]

end OfAntipodeOfAdjoin
end HopfAlgebra
