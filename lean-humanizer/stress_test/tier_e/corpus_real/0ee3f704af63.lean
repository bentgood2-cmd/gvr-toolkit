import Mathlib.Analysis.SpecialFunctions.Sigmoid

namespace Real

theorem lhs_sigmoid_zero : sigmoid 0 = 2⁻¹ := by norm_num [sigmoid]

end Real
