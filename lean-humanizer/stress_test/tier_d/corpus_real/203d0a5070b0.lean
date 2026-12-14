import Mathlib.Dynamics.Ergodic.Conservative

namespace MeasureTheory
open Set Filter Finset Function TopologicalSpace
open scoped Topology
variable {α : Type*} [MeasurableSpace α] {f : α → α} {s : Set α} {μ : Measure α}
open Measure
namespace Conservative

theorem lhs_exists_mem_iterate_mem (hf : Conservative f μ)
    (hsm : NullMeasurableSet s μ) (hs₀ : μ s ≠ 0) :
    ∃ x ∈ s, ∃ m ≠ 0, f^[m] x ∈ s := by
  rcases hsm.exists_measurable_subset_ae_eq with ⟨t, hsub, htm, hts⟩
  rcases hf.exists_mem_iterate_mem' htm (by rwa [measure_congr hts]) with ⟨x, hxt, m, hm₀, hmt⟩
  exact ⟨x, hsub hxt, m, hm₀, hsub hmt⟩

end Conservative
end MeasureTheory
