import Mathlib.MeasureTheory.Function.LpSeminorm.LpNorm

set_option doc.verso true
set_option doc.verso.suggestions false
open Filter
open scoped BigOperators ComplexConjugate ENNReal NNReal
namespace MeasureTheory
variable {α E : Type*} {m : MeasurableSpace α} {p : ℝ≥0∞} {μ : Measure α}
  [NormedAddCommGroup E] {f g h : α → E}

theorem lhs_lpNorm_measure_zero (f : α → E) : lpNorm f p (0 : Measure α) = 0 := by simp [lpNorm]

end MeasureTheory
