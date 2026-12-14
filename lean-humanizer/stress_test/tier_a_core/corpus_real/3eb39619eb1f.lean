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

theorem lhs_get_alter (h : m.1.WF) {k k' : α} {f : Option β → Option β}
    (hc : (Const.alter m k f).contains k') :
    Const.get (Const.alter m k f) k' hc =
      if heq : k == k' then
        haveI h' : (f (Const.get? m k)).isSome := by rwa [contains_alter _ h, ite_eq_left heq] at hc
        (f (Const.get? m k)).get <| h'
      else
        haveI h' : m.contains k' := by rwa [contains_alter _ h, ite_eq_right heq] at hc
        Const.get m k' h' := by
  simp_to_model [Const.alter, Const.get, Const.get?] using List.Const.getValue_alterKey

end Const
end Alter
end Raw₀
end Std.DHashMap.Internal
