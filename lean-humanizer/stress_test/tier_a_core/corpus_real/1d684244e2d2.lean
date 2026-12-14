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
end Const
end Raw
namespace Raw
variable [BEq α] [Hashable α] {m : Raw α β}
open Internal.Raw Internal.Raw₀
section Alter
namespace Const
variable {β : Type v} {m : Raw α (fun _ => β)}
end Const
end Alter
section Modify
namespace Const
variable {β : Type v} {m : Raw α (fun _ => β)}
end Const
end Modify
namespace Equiv
section Raw
variable {α : Type u} {β : α → Type v} {m m₁ m₂ m₃ : Std.DHashMap.Raw α β}
section Const
variable {β : Type v} {m₁ m₂ : DHashMap.Raw α fun _ => β}
end Const
end Raw
variable {m₁ m₂ : Std.DHashMap.Raw α β}
section Const
variable {β : Type v} {m₁ m₂ : DHashMap.Raw α fun _ => β}
end Const
end Equiv
namespace Const
variable {β : Type v} {m₁ m₂ : DHashMap.Raw α fun _ => β}
end Const
section filterMap
namespace Const
variable {β : Type v} {γ : Type w} {m : Raw α (fun _ => β)}
end Const
end filterMap
section filter
namespace Const
variable {β : Type v} {γ : Type w} {m : Raw α (fun _ => β)}

theorem lhs_getD_filter [EquivBEq α] [LawfulHashable α]
    {f : α → β → Bool} {k : α} {fallback : β} (h : m.WF) :
    Const.getD (m.filter f) k fallback = ((Const.get? m k).pfilter (fun x h' =>
      f (m.getKey k ((mem_iff_isSome_get? h).mpr (Option.isSome_of_eq_some h'))) x)).getD fallback := by
  simp_to_raw using Raw₀.Const.getD_filter

end Const
end filter
end Raw
end Std.DHashMap
