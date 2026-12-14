import Mathlib.Probability.Moments.IntegrableExpMul

open MeasureTheory Filter Real
open scoped MeasureTheory ProbabilityTheory ENNReal NNReal Topology
namespace ProbabilityTheory
variable {Ω : Type*} {m : MeasurableSpace Ω} {X : Ω → ℝ} {μ : Measure Ω} {t u v : ℝ}
section Interval
end Interval
section IntegrableExpSet
end IntegrableExpSet
section FiniteMoments
section IntegrableExpSet

theorem lhs_sub_half_inf_sub_mem_Ioo {l u v : ℝ} (hv : v ∈ Set.Ioo l u) :
    v - ((v - l) ⊓ (u - v)) / 2 ∈ Set.Ioo l u := by
  grind

end IntegrableExpSet
end FiniteMoments
end ProbabilityTheory
