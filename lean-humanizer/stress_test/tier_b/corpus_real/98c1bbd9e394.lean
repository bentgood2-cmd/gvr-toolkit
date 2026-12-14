import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp

noncomputable section
open scoped Asymptotics Topology Filter
open Set
namespace Complex
end Complex
section
variable {f : ℂ → ℂ} {f' x : ℂ} {s : Set ℂ}
end
section
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℂ E] {f : E → ℂ} {f' : StrongDual ℂ E}
  {x : E} {s : Set E}
end
namespace Real
variable {x y : ℝ}
end Real
section iteratedDeriv
namespace Complex

theorem lhs_iteratedDeriv_odd_cosh (n : ℕ) :
    iteratedDeriv (2 * n + 1) cosh = sinh := by simp

end Complex
end iteratedDeriv
end
