import Mathlib.Data.Analysis.Filter

open Set Filter
variable {α : Type*} {β : Type*} {σ : Type*} {τ : Type*}
namespace CFilter
section
variable [PartialOrder α] (F : CFilter α σ)
end
end CFilter
namespace Filter.Realizer

theorem lhs_mem_sets {f : Filter α} (F : f.Realizer) {a : Set α} : a ∈ f ↔ ∃ b, F.F b ⊆ a := by
  cases F; subst f; rfl

end Filter.Realizer
