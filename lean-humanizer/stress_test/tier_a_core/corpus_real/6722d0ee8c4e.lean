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

theorem lhs_getKey_b_diff_of_mem_right [EquivBEq α] [LawfulHashable α] [Inhabited α] (h₁ : m₁.WF) (h₂ : m₂.WF)
    {k : α} (mem : k ∈ m₂) :
    (m₁ \ m₂).getKey! k = default := by
  rw [mem_iff_contains] at mem
  revert mem
  simp only [SDiff.sdiff]
  simp_to_raw using Raw₀.getKey!_diff_of_contains_right

end Diff
end insertMany
end Raw
end Std.DHashMap
