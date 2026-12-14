import Mathlib.NumberTheory.EulerProduct.DirichletLSeries

open Complex
variable {s : ℂ}
open Filter Nat EulerProduct
open scoped Topology
open scoped LSeries.notation
open LSeries
open DirichletCharacter
section LogDirichlet
open Real hiding log exp_nat_mul exp_add
open ArithmeticFunction Summable
variable {N : ℕ} (χ : DirichletCharacter ℂ N) {s : ℂ}

theorem lhs_riemannZeta_eq_exp_LSeries {s : ℂ} (hs : 1 < s.re) :
    exp (LSeries (fun (n : ℕ) ↦ Λ n / Real.log n) s) = riemannZeta s := by
  rw [← LSeries_one_eq_riemannZeta hs]
  convert LSeries_eq_exp_LSeries (1 : DirichletCharacter ℂ 1) hs
  <;> simp [MulChar.one_apply <| isUnit_of_subsingleton _]

end LogDirichlet
