import Mathlib.MeasureTheory.Function.LpSpace.Indicator

noncomputable section
open MeasureTheory Filter
open scoped NNReal ENNReal Topology symmDiff
variable {α E : Type*} {m : MeasurableSpace α} {p : ℝ≥0∞} {μ : Measure α} [NormedAddCommGroup E]
namespace MeasureTheory
section Topology
variable {X : Type*} [TopologicalSpace X] [MeasurableSpace X]
  {μ : Measure X} [IsFiniteMeasureOnCompacts μ]
end Topology
section IndicatorConstLp
open Set Function
variable {s : Set α} {hs : MeasurableSet s} {hμs : μ s ≠ ∞} {c : E}
end IndicatorConstLp
section const
variable (μ p)
variable [IsFiniteMeasure μ] (c : E)

theorem Lp.lhs_norm_const [NeZero μ] (hp_zero : p ≠ 0) :
    ‖Lp.const p μ c‖ = ‖c‖ * μ.real Set.univ ^ (1 / p.toReal) := by
  have := NeZero.ne μ
  rw [← MemLp.toLp_const, Lp.norm_toLp,
    eLpNorm_const _ hp_zero this]
  rw [measureReal_def, ENNReal.toReal_mul, toReal_eNorm, ← ENNReal.toReal_rpow]

end const
end MeasureTheory
end
