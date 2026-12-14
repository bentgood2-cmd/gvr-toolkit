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
end Union
namespace Const
variable {β : Type v} {m₁ m₂ : Raw α (fun _ => β)}
end Const
section Inter
variable {m₁ m₂ : Raw α β}
end Inter
namespace Const
variable {β : Type v} {m₁ m₂ : Raw α (fun _ => β)}
end Const
section Diff
variable {m₁ m₂ : Raw α β}
end Diff
namespace Const
variable {β : Type v} {m₁ m₂ : Raw α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : Raw α (fun _ => β)}
variable {ρ : Type w} [ForIn Id ρ (α × β)]
variable {m : Raw α (fun _ => Unit)}
variable {ρ : Type w} [ForIn Id ρ α]
end Const
end insertMany
end Raw
namespace Raw
variable [BEq α] [Hashable α]
open Internal.Raw Internal.Raw₀
section BEq
variable {m₁ m₂ : Raw α β} [LawfulBEq α] [∀ k, BEq (β k)]
end BEq
section
variable {β : Type v} {m₁ m₂ : Raw α (fun _ => β)}
end
namespace Const
variable {β : Type v}

theorem lhs_getKeyD_ofList_of_contains_eq_false [EquivBEq α] [LawfulHashable α]
    {l : List (α × β)} {k fallback : α}
    (contains_eq_false : (l.map Prod.fst).contains k = false) :
    (ofList l).getKeyD k fallback = fallback := by
  simp_to_raw using Raw₀.Const.getKeyD_insertMany_emptyWithCapacity_list_of_contains_eq_false

end Const
end Raw
end Std.DHashMap
