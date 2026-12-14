import Std.Data.ExtDHashMap.Lemmas

set_option linter.missingDocs true
set_option autoImplicit false
attribute [local instance] Std.DHashMap.isSetoid
universe u v w w'
variable {α : Type u} {_ : BEq α} {_ : Hashable α}
variable {β : α → Type v} {γ : α → Type w}
namespace Std.ExtDHashMap
variable {m : ExtDHashMap α β}
namespace Const
variable {β : Type v} {m : ExtDHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : ExtDHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : ExtDHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : ExtDHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : ExtDHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : ExtDHashMap α (fun _ => β)}
end Const
section insertMany
variable {ρ : Type w} [ForIn Id ρ ((a : α) × β a)]
namespace Const
variable {β : Type v} {m : ExtDHashMap α (fun _ => β)}
variable {ρ : Type w} [ForIn Id ρ (α × β)]
variable {m : ExtDHashMap α (fun _ => Unit)}
variable {ρ : Type w} [ForIn Id ρ α]
end Const
end insertMany
end ExtDHashMap
namespace ExtDHashMap
namespace Const
variable {β : Type v}
end Const
section Union
variable (m₁ m₂ : ExtDHashMap α β)
variable {m₁ m₂}
end Union
namespace Const
variable {β : Type v} {m₁ m₂ : ExtDHashMap α (fun _ => β)}
end Const
section Inter
variable (m₁ m₂ : ExtDHashMap α β)
variable {m₁ m₂}
end Inter
namespace Const
variable {β : Type v} {m₁ m₂ : ExtDHashMap α (fun _ => β)}
end Const
section Diff
variable {m₁ m₂ : ExtDHashMap α β}
end Diff
namespace Const
variable {β : Type v} {m₁ m₂ : ExtDHashMap α (fun _ => β)}
end Const
variable {m : ExtDHashMap α β}
section Alter

theorem lhs_alter_eq_empty_iff_erase_eq_empty [LawfulBEq α] {k : α} {f : Option (β k) → Option (β k)} :
    m.alter k f = ∅ ↔ m.erase k = ∅ ∧ f (m.get? k) = none := by
  cases m with | mk m
  simpa only [← isEmpty_iff, ← Option.isNone_iff_eq_none, ← Bool.and_eq_true, Bool.coe_iff_coe] using!
    DHashMap.isEmpty_alter_eq_isEmpty_erase

end Alter
end ExtDHashMap
