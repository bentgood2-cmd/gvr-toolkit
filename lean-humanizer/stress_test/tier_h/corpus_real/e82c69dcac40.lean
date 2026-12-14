import Mathlib.Algebra.MvPolynomial.Eval

noncomputable section
open Set Function Finsupp AddMonoidAlgebra
open scoped Pointwise
universe u v w x
variable {R : Type u} {S₁ : Type v} {S₂ : Type w} {S₃ : Type x}
namespace MvPolynomial
variable {σ : Type*} {a a' a₁ a₂ : R} {e : ℕ} {n m : σ} {s : σ →₀ ℕ}
section CommSemiring
variable [CommSemiring R] [CommSemiring S₁] {p q : MvPolynomial σ R}
section Eval₂
variable (f : R →+* S₁) (g : σ → S₁)
section
end
section
end
end Eval₂
section Eval
variable {f : σ → R}
end Eval
section Map
variable (f : R →+* S₁)
end Map
section Aeval
variable [Algebra R S₁] [CommSemiring S₂]
variable (f : σ → S₁)
variable (R)

theorem _root_.Algebra.lhs_adjoin_eq_range (s : Set S₁) :
    Algebra.adjoin R s = (MvPolynomial.aeval ((↑) : s → S₁)).range := by
  rw [← Algebra.adjoin_range_eq_range_aeval, Subtype.range_coe]

end Aeval
end CommSemiring
end MvPolynomial
end
