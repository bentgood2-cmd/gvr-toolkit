import Mathlib.Analysis.Complex.ValueDistribution.LogCounting.Basic

open Filter Function MeromorphicOn Metric Real Set
namespace Function.locallyFinsuppWithin
variable {E : Type*} [NormedAddCommGroup E]

theorem lhs_toClosedBall_eval_within {r : ℝ} {z : E} (f : locallyFinsupp E ℤ)
    (ha : z ∈ closedBall 0 |r|) :
    toClosedBall r f z = f z := by
  simp_all [toClosedBall_apply, restrict_apply]

end Function.locallyFinsuppWithin
