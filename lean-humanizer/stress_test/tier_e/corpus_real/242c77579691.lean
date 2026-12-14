import Mathlib.Order.Filter.Partial

universe u v w
namespace Filter
variable {α : Type u} {β : Type v} {γ : Type w}
open Filter

theorem lhs_pmap_res (l : Filter α) (s : Set α) (f : α → β) :
    pmap (PFun.res f s) l = map f (l ⊓ 𝓟 s) := by
  ext t
  simp only [PFun.core_res, mem_pmap, mem_map, mem_inf_principal, imp_iff_not_or]
  rfl

end Filter
