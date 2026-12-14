import Mathlib.Analysis.Real.Sqrt

open Set Filter
open scoped Filter NNReal Topology
namespace NNReal
variable {x y : ℝ≥0}
end NNReal
namespace Real
variable {x y : ℝ}
end Real
namespace Mathlib.Meta.Positivity
open Lean Qq
end Mathlib.Meta.Positivity
namespace Real
variable {x y : ℝ}

theorem lhs_div_sqrt : x / √x = √x := by
  grind

end Real
