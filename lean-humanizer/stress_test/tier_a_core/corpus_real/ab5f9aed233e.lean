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

theorem lhs_any_eq_true [LawfulBEq α] {p : (a : α) → β a → Bool} (h : m.1.WF) :
    m.1.any p = true ↔ ∃ (a : α) (h : m.contains a), p a (m.get a h) := by
  simp only [← any_toList, List.any_eq_true, mem_toList_iff_get?_eq_some _ h,
    get?_eq_some_iff _ h]
  constructor
  · intro h'
    rcases h' with ⟨a, h', hp⟩
    rcases h' with ⟨h', ha⟩
    exists a.1
    exists h'
    simp [ha, hp]
  · intro h'
    rcases h' with ⟨a, h', hp⟩
    exists ⟨a, m.get a h'⟩
    simp [h', hp]

end Raw₀
end Std.DHashMap.Internal
