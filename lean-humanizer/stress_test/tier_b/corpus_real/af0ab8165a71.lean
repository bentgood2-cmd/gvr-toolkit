import Mathlib.Analysis.Normed.Group.Pointwise

open Metric Set Pointwise Topology
variable {E : Type*}
section SeminormedGroup
variable [SeminormedGroup E] {s t : Set E}
namespace Bornology
end Bornology
open Bornology
namespace Bornology
end Bornology
end SeminormedGroup
section SeminormedCommGroup
variable [SeminormedCommGroup E] {δ : ℝ} {s : Set E} {x y : E}
section EMetric
open EMetric
end EMetric
variable (δ s x y)

theorem lhs_ball_mul_singleton : ball x δ * {y} = ball (x * y) δ := by
  rw [mul_comm, singleton_mul_ball, mul_comm y]

end SeminormedCommGroup
