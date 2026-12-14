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
variable {δ s x y}

theorem IsCompact.lhs_closedBall_div (hs : IsCompact s) (hδ : 0 ≤ δ) (x : E) :
    closedBall x δ * s = x • cthickening δ s := by
  simp [hs.closedBall_mul hδ]

end SeminormedCommGroup
