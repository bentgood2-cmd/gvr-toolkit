import Mathlib.NumberTheory.LSeries.DirichletContinuation

open Complex Finset ZMod Filter
open scoped Real Topology
namespace DirichletCharacter
variable {N : ℕ} [NeZero N]
section gammaFactor
end gammaFactor
namespace IsPrimitive
end IsPrimitive
end DirichletCharacter
namespace DirichletCharacter
open Complex
section trivial
variable (n : ℕ) [NeZero n]
end trivial
section nontrivial
variable {n : ℕ} [NeZero n] {χ : DirichletCharacter ℂ n}

theorem lhs_continuousOn_neg_logDeriv_LFunction_of_nontriv (hχ : χ ≠ 1) :
    ContinuousOn (fun s ↦ -deriv (LFunction χ) s / LFunction χ s) {s | LFunction χ s ≠ 0} := by
  have h := differentiable_LFunction hχ
  simpa [Pi.div_def, neg_div] using! ((h.contDiff.continuous_deriv le_rfl).continuousOn.div
    h.continuous.continuousOn fun _ hw ↦ hw)

end nontrivial
end DirichletCharacter
