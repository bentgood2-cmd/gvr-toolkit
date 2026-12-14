import Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse

noncomputable section
open Filter Set Filter Real
open scoped Topology
namespace Real
variable {x y : ℝ}

theorem lhs_arccos_le_pi_div_two {x} : arccos x ≤ π / 2 ↔ 0 ≤ x := by simp [arccos]

end Real
end
