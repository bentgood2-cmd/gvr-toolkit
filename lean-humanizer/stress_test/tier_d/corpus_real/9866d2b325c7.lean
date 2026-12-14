import Mathlib.MeasureTheory.Integral.IntervalIntegral.Periodic

open Set Function MeasureTheory MeasureTheory.Measure TopologicalSpace AddSubgroup intervalIntegral
open scoped MeasureTheory NNReal ENNReal
namespace AddCircle
variable (T : ℝ) [hT : Fact (0 < T)]
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
end AddCircle
namespace UnitAddCircle

theorem lhs_measure_univ : volume (Set.univ : Set UnitAddCircle) = 1 := by simp

end UnitAddCircle
