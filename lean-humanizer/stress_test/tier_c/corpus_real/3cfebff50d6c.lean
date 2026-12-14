import Mathlib.Topology.Instances.ENNReal.Lemmas

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
open Filter Function Metric Set Topology
open scoped Finset ENNReal NNReal
variable {α : Type*} {β : Type*} {γ : Type*}
namespace ENNReal
variable {a b : ℝ≥0∞} {r : ℝ≥0} {x : ℝ≥0∞} {ε : ℝ≥0∞}
section TopologicalSpace
open TopologicalSpace
end TopologicalSpace
section Liminf
end Liminf

theorem lhs_tendsto_toReal_zero_iff {ι} {fi : Filter ι} {f : ι → ℝ≥0∞}
    (hf : ∀ i, f i ≠ ∞ := by finiteness) :
    Tendsto (fun n ↦ (f n).toReal) fi (𝓝 0) ↔ Tendsto f fi (𝓝 0) := by
  rw [← ENNReal.toReal_zero, tendsto_toReal_iff hf ENNReal.zero_ne_top]

end ENNReal
end
