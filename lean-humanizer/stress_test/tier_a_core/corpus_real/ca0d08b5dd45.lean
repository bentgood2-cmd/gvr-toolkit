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

theorem lhs_get_q_eq_of_equiv (h₁ : m₁.1.WF) (h₂ : m₂.1.WF) (h : m₁.1 ~m m₂.1) {k : α} :
    get? m₁ k = get? m₂ k := by
  simp_to_model [Const.get?] using List.getValue?_of_perm _ h.1

end Const
end Equiv
end Raw₀
end Std.DHashMap.Internal
