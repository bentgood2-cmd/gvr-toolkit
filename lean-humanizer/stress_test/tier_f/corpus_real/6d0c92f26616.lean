import Mathlib.Algebra.Algebra.Unitization

section Notation
open Lean.PrettyPrinter.Delaborator
end Notation
namespace Unitization
section Basic
variable {R A : Type*}
section
variable (A)
end
section
variable (R)
end
end Basic
section Additive
variable {T : Type*} {S : Type*} {R : Type*} {A : Type*}
section
variable (A)
end
section
variable (R)
end
variable [Semiring S] [Semiring R] [AddCommMonoid A] [SMul R A] [Module S R] [Module S A]
end Additive
section Mul
variable {R A : Type*}
section
variable (A)
end
section
variable (R)
end
variable (R A)
end Mul
section Star
variable {R A : Type*}
end Star
section Algebra
variable (S R A : Type*) [CommSemiring S] [CommSemiring R] [NonUnitalSemiring A] [Module R A]
  [IsScalarTower R A A] [SMulCommClass R A A] [Algebra S R] [DistribMulAction S A]
  [IsScalarTower S R A]
end Algebra
section coe
end coe
section AlgHom
variable {S R A : Type*} [CommSemiring S] [CommSemiring R] [NonUnitalSemiring A] [Module R A]
  [SMulCommClass R A A] [IsScalarTower R A A] {B : Type*} [Semiring B] [Algebra S B] [Algebra S R]
  [DistribMulAction S A] [IsScalarTower S R A] {C : Type*} [Semiring C] [Algebra R C]

theorem lhs_algHom_ext {F : Type*}
    [FunLike F (Unitization R A) B] [AlgHomClass F S (Unitization R A) B] {φ ψ : F}
    (h : ∀ a : A, φ a = ψ a)
    (h' : ∀ r, φ (algebraMap R (Unitization R A) r) = ψ (algebraMap R (Unitization R A) r)) :
    φ = ψ := by
  refine DFunLike.ext φ ψ (fun x ↦ ?_)
  induction x
  simp only [map_add, ← algebraMap_eq_inl, h, h']

end AlgHom
end Unitization
