import Mathlib.MeasureTheory.VectorMeasure.Variation.Defs

variable {X : Type*} {mX : MeasurableSpace X}
open scoped ENNReal
namespace MeasureTheory.VectorMeasure
variable {V : Type*} [TopologicalSpace V] [ENormedAddCommMonoid V] [T2Space V]

theorem lhs_isSigmaSubadditiveSetFun_eNorm (μ : VectorMeasure X V) :
    IsSigmaSubadditiveSetFun (‖μ ·‖ₑ) := by
  intro s hs
  have hmeas : ∀ i, MeasurableSet (s i).val := fun i => (s i).prop
  simpa [VectorMeasure.of_disjoint_iUnion hmeas hs] using eNorm_tsum_le_tsum_eNorm

end MeasureTheory.VectorMeasure
