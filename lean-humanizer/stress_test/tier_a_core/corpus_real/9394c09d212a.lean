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

theorem lhs_getKeyD_insertMany_emptyWithCapacity_list_of_contains_eq_false [EquivBEq α] [LawfulHashable α]
    {l : List ((a : α) × β a)} {k fallback : α}
    (h : (l.map Sigma.fst).contains k = false) :
    (insertMany emptyWithCapacity l).1.getKeyD k fallback = fallback := by
  rw [getKeyD_insertMany_list_of_contains_eq_false _ Raw.WF.emptyWithCapacity₀ h]
  apply getKeyD_emptyWithCapacity

end insertMany
end Raw₀
end Std.DHashMap.Internal
