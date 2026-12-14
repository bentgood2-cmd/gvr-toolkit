import Mathlib.MeasureTheory.Measure.Regular

open Set Filter ENNReal NNReal TopologicalSpace CompleteLattice
open scoped symmDiff Topology
namespace MeasureTheory
namespace Measure
namespace InnerRegularWRT
variable {α : Type*} {m : MeasurableSpace α} {μ : Measure α} {p q : Set α → Prop} {U : Set α}
  {ε : ℝ≥0∞}

theorem lhs_trans {q' : Set α → Prop} (H : InnerRegularWRT μ p q) (H' : InnerRegularWRT μ q q') :
    InnerRegularWRT μ p q' := by
  intro U hU r hr
  rcases H' hU r hr with ⟨F, hFU, hqF, hF⟩; rcases H hqF _ hF with ⟨K, hKF, hpK, hrK⟩
  exact ⟨K, hKF.trans hFU, hpK, hrK⟩

end InnerRegularWRT
end Measure
end MeasureTheory
