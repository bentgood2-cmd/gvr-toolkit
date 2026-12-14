import Mathlib.RingTheory.MvPowerSeries.Basic

noncomputable section
open Finset (antidiagonal mem_antidiagonal)
namespace MvPowerSeries
open Finsupp
variable {σ R : Type*}
section Semiring
variable [Semiring R]
variable (m n : σ →₀ ℕ) (φ ψ : MvPowerSeries σ R)
end Semiring
section Semiring
variable [Semiring R]
end Semiring
section Map
variable {S T : Type*} [Semiring R] [Semiring S] [Semiring T]
variable (f : R →+* S) (g : S →+* T)
end Map
section toSubring
variable [Ring R] (p : MvPowerSeries σ R) (T : Subring R) (hp : ∀ n, p.coeff n ∈ T)
end toSubring
section Semiring
variable [Semiring R]
end Semiring
section CommSemiring
open Finset.HasAntidiagonal Finset
variable {R : Type*} [CommSemiring R] {ι : Type*}
end CommSemiring
section Algebra
variable {A : Type*} [CommSemiring R] [Semiring A] [Algebra R A]
  {B : Type*} [Semiring B] [Algebra R B]
end Algebra
end MvPowerSeries
namespace MvPolynomial
open Finsupp
variable {σ : Type*} {R : Type*} [CommSemiring R] (φ ψ : MvPolynomial σ R)
variable (σ R)
variable {σ R φ ψ}
variable (φ ψ)
section Algebra
variable (A : Type*) [CommSemiring A] [Algebra R A]

theorem _root_.MvPowerSeries.lhs_monomial_eq (e : σ →₀ ℕ) (r : σ → R) :
    MvPowerSeries.monomial e (e.prod (fun s n => r s ^ n))
      = e.prod fun s e => (r s • MvPowerSeries.X s) ^ e := by
  rw [MvPowerSeries.prod_smul_X_eq_smul_monomial_one, ← map_smul, smul_eq_mul, mul_one]

end Algebra
end MvPolynomial
end
