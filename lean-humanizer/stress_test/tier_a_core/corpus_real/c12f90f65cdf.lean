import Std.Data.DHashMap.Internal.RawLemmas

set_option linter.missingDocs true
set_option autoImplicit false
open Std.Internal.List
open Std.Internal
universe u v w w'
variable {α : Type u} {β : α → Type v}
namespace Std.DHashMap.Internal
section empty
variable [BEq α] [Hashable α]
end empty
namespace Raw₀
variable (m : Raw₀ α β)
variable [BEq α] [Hashable α]
open Lean
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β)) (h : m.1.WF)
end Const
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β)) (h : m.1.WF)
end Const
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β)) (h : m.1.WF)
end Const
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β)) (h : m.1.WF)
end Const
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β)) (h : m.1.WF)
end Const
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β)) (h : m.1.WF)
end Const
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β))
end Const
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β))
end Const
section monadic
variable {α : Type u} {β : α → Type v} (m : Raw₀ α β) {δ : Type w} {m' : Type w → Type w'}
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β))
end Const
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β))
end Const
end monadic
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β))
end Const
section insertMany
variable {ρ : Type w} [ForIn Id ρ ((a : α) × β a)]
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β))
variable {ρ : Type w} [ForIn Id ρ (α × β)]
variable (m : Raw₀ α (fun _ => Unit))
variable {ρ : Type w} [ForIn Id ρ α]
end Const
namespace Const
variable {β : Type v}
end Const
end insertMany
section BEq
variable {m₁ m₂ : Raw₀ α β} [LawfulBEq α] [∀ k, BEq (β k)]
end BEq
section
variable {β : Type v} {m₁ m₂ : Raw₀ α (fun _ => β)}
end
section Union
variable (m₁ m₂ : Raw₀ α β)
variable {m₁ m₂}
end Union
namespace Const
variable {β : Type v} {m₁ m₂ : Raw₀ α (fun _ => β)}
end Const
section Inter
variable {m₁ m₂ : Raw₀ α β}
end Inter
namespace Const
variable {β : Type v} {m₁ m₂ : Raw₀ α (fun _ => β)}
end Const
section Diff
variable {m₁ m₂ : Raw₀ α β}
end Diff
namespace Const
variable {β : Type v} {m₁ m₂ : Raw₀ α (fun _ => β)}
end Const
section Alter
namespace Const
variable {β : Type v} [EquivBEq α] [LawfulHashable α] (m : Raw₀ α (fun _ => β))
end Const
end Alter
section Modify
variable [LawfulBEq α]
namespace Const
variable {β : Type v} [EquivBEq α] [LawfulHashable α] (m : Raw₀ α (fun _ => β))
end Const
end Modify
section Equiv
open scoped DHashMap.Raw
section Raw
variable {α : Type u}
variable {β : α → Type v} (m₁ m₂ : Raw α β)
variable (m₁ m₂ : Raw₀ α β)
namespace Const
end Const
end Raw
variable (m₁ m₂ : Raw₀ α β)
namespace Const
variable {β : Type v} (m₁ m₂ : Raw₀ α fun _ => β)
variable [EquivBEq α] [LawfulHashable α]
end Const
end Equiv
section filterMap
section raw
variable {α : Type u} {β : α → Type v} {γ : α → Type w} (m : Raw₀ α β)
end raw
variable {γ : α → Type w}
namespace Const
variable {β : Type v} {γ : Type w} (m : Raw₀ α (fun _ => β))
end Const
end filterMap
section filter
section raw
variable {α : Type u} {β : α → Type v} (m : Raw₀ α β)
end raw
namespace Const
variable {β : Type v} {γ : Type w} (m : Raw₀ α (fun _ => β))
end Const
end filter
section map
section raw
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {δ : α → Type w'} (m : Raw₀ α β)
end raw
variable {γ : α → Type w}

theorem lhs_contains_map [EquivBEq α] [LawfulHashable α]
    {f : (a : α) → β a → γ a} {k : α} (h : m.1.WF) :
    (m.map f).contains k = m.contains k := by
  simp_to_model [map, contains] using List.containsKey_map

end map
end Raw₀
end Std.DHashMap.Internal
