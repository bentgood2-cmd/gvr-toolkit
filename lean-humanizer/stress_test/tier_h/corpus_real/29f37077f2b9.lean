import Mathlib.Analysis.SpecialFunctions.Pow.Deriv

open scoped Real Topology NNReal ENNReal
open Filter
namespace Complex
end Complex
section fderiv
open Complex
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℂ E] {f g : E → ℂ} {f' g' : StrongDual ℂ E}
  {x : E} {s : Set E} {c : ℂ}
end fderiv
section deriv
open Complex
variable {f g : ℂ → ℂ} {s : Set ℂ} {f' g' x c : ℂ}

theorem Complex.lhs_deriv_const_cpow_id (c : ℂ) (x : ℂ) :
    deriv (fun z ↦ c ^ z) x = log c * c ^ x := by
  simpa using Complex.deriv_const_cpow (differentiableAt_id (x := x)) c

end deriv
