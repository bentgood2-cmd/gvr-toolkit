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

theorem lhs_union_insert_right_equiv_insert_union [EquivBEq α] [LawfulHashable α] {p : (a : α) × β a}
    (h₁ : m₁.val.WF) (h₂ : m₂.val.WF) :
    (m₁.union (m₂.insert p.fst p.snd)).1.Equiv ((m₁.union m₂).insert p.fst p.snd).1 := by
  simp_to_model [Equiv, union, insert]
  apply List.Perm.trans
  . apply insertList_perm_of_perm_second
    simp_to_model [Equiv, insert]
    . apply insertEntry_of_perm
      . wf_trivial
      . apply List.Perm.refl
    . constructor
      rw [← Raw.keys_eq_keys_toListModel]
      exact m₁.distinct_keys h₁
    . apply List.DistinctKeys.perm
      . apply toListModel_insert
        . wf_trivial
      . apply List.DistinctKeys.insertEntry
        . constructor
          rw [← Raw.keys_eq_keys_toListModel]
          exact m₂.distinct_keys h₂
  . apply List.Perm.trans
    . apply insertList_insertEntry_right_equiv_insertEntry_insertList
      any_goals wf_trivial
    . apply insertEntry_of_perm
      . apply List.DistinctKeys.insertList
        . wf_trivial
      . apply List.Perm.symm
        . apply toListModel_union (by wf_trivial) (by wf_trivial)

end Union
end Raw₀
end Std.DHashMap.Internal
