import Mathlib.Topology.EMetricSpace.BoundedVariation

open scoped NNReal ENNReal Topology UniformConvergence
open Set Filter OrderDual
variable {α : Type*} [LinearOrder α] {E M : Type*} [TopologicalSpace E] [WeakPseudoEMetricSpace E]
  [PseudoEMetricSpace M]
namespace eVariationOn
section Monotone
variable {β : Type*} [LinearOrder β]
open OrderDual
end Monotone

theorem _root_.BoundedVariationOn.lhs_exists_tendsto_atTop [CompleteSpace M] [hM : Nonempty M]
    {f : α → M} {s : Set α} (hf : BoundedVariationOn f s) :
    ∃ l, Tendsto f (𝓟 s ⊓ atTop) (𝓝 l) := by
  rcases eq_empty_or_nonempty s with rfl | hs
  · simp
  · exact hf.exists_tendsto_left_of_filter _
      (fun y hy ↦ inter_mem_inf (mem_principal_self s) (Ici_mem_atTop _)) hs

end eVariationOn
