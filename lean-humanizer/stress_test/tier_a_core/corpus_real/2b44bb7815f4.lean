import Std.Data.DHashMap.RawLemmas

open Std.DHashMap.Internal
set_option linter.missingDocs true
set_option autoImplicit false
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : α → Type w}
namespace Std.DHashMap
namespace Internal.Raw
open Lean Elab Meta Tactic
open Internal.Raw₀
end Internal.Raw
namespace Raw
open Internal.Raw₀ Internal.Raw
variable {m : Raw α β}
variable [BEq α] [Hashable α]
namespace Const
variable {β : Type v} {m : DHashMap.Raw α (fun _ => β)} (h : m.WF)
end Const
namespace Const
variable {β : Type v} {m : DHashMap.Raw α (fun _ => β)} (h : m.WF)
end Const
namespace Const
variable {β : Type v} {m : DHashMap.Raw α (fun _ => β)} (h : m.WF)
end Const
namespace Const
variable {β : Type v} {m : DHashMap.Raw α (fun _ => β)} (h : m.WF)
end Const
namespace Const
variable {β : Type v} {m : DHashMap.Raw α (fun _ => β)} (h : m.WF)
end Const
namespace Const
variable {β : Type v} {m : DHashMap.Raw α (fun _ => β)} (h : m.WF)
end Const
namespace Const
variable {β : Type v} {m : Raw α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : Raw α (fun _ => β)}
end Const
section monadic
variable {m : Raw α β} {δ : Type w} {m' : Type w → Type w'}
namespace Const
variable {β : Type v} {m : Raw α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : Raw α (fun _ => β)}
end Const
end monadic
namespace Const
variable {β : Type v} {m : Raw α (fun _ => β)}
end Const
section insertMany
variable {ρ : Type w} [ForIn Id ρ ((a : α) × β a)]
section Union
variable {β : α → Type v}
variable (m₁ m₂ : Raw α β)
variable {m₁ m₂}

theorem lhs_getKey_b_union_of_not_mem_left [Inhabited α]
    [EquivBEq α] [LawfulHashable α] (h₁ : m₁.WF) (h₂ : m₂.WF) {k : α}
    (not_mem : ¬k ∈ m₁) :
    (m₁ ∪ m₂).getKey! k = m₂.getKey! k := by
  rw [← contains_eq_false_iff_not_mem] at not_mem
  revert not_mem
  simp only [Union.union]
  simp_to_raw using getKey!_union_of_contains_eq_false_left

end Union
end insertMany
end Raw
end Std.DHashMap
