import Mathlib.Analysis.SpecialFunctions.Arsinh

noncomputable section
open Function Filter Set
open scoped Topology
namespace Real
variable {x y : ℝ}

theorem lhs_arsinh_nonneg_iff : 0 ≤ arsinh x ↔ 0 ≤ x := by rw [← sinh_le_sinh, sinh_zero, sinh_arsinh]

end Real
end
