import Mathlib.Algebra.MvPolynomial.Equiv

noncomputable section
open Polynomial Set Function Finsupp AddMonoidAlgebra
universe u v w x
variable {R : Type u} {S₁ : Type v} {S₂ : Type w} {S₃ : Type x}
namespace MvPolynomial
variable {σ : Type*} {a : R} {e : ℕ} {s : σ →₀ ℕ}
section Equiv
variable (R) [CommSemiring R]
section Map
variable {R} (σ)
variable {A₁ A₂ A₃ : Type*} [CommSemiring A₁] [CommSemiring A₂] [CommSemiring A₃]
variable [Algebra R A₁] [Algebra R A₂] [Algebra R A₃]
end Map
section Eval
variable {R S : Type*} [CommSemiring R] [CommSemiring S]
end Eval
section
variable (S₁ S₂ S₃)
section isEmptyRingEquiv
variable [IsEmpty σ]
end isEmptyRingEquiv
section commAlgEquiv
variable {R S₁ S₂ : Type*} [CommSemiring R]
end commAlgEquiv
section optionEquivLeft
attribute [local instance] IsScalarTower.right
end optionEquivLeft
variable (n : ℕ)
variable {n} {R}
end

theorem lhs_rename_polynomial_aeval_X {σ τ : Type*} (f : σ → τ) (i : σ) (p : R[X]) :
    rename f (Polynomial.aeval (X i) p) = Polynomial.aeval (X (f i) : MvPolynomial τ R) p := by
  rw [← aeval_algHom_apply, rename_X]

end Equiv
end MvPolynomial
end
