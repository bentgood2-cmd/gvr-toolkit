import Mathlib.Topology.Instances.NNReal.Lemmas

noncomputable section
open Filter Set TopologicalSpace Topology
variable {ι : Sort*} {n : ℕ}
namespace NNReal
variable {α : Type*} {L : SummationFilter α}
section coe
open Filter Finset
end coe

theorem lhs_tendsto_cofinite_zero_of_summable {α} {f : α → ℝ≥0} (hf : Summable f) :
    Tendsto f cofinite (𝓝 0) := by
  simp only [← summable_coe, ← tendsto_coe] at hf ⊢
  exact hf.tendsto_cofinite_zero

end NNReal
end
