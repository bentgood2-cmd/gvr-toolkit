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

theorem lhs_getKeyD_inter_of_not_mem_right [EquivBEq α] [LawfulHashable α]
    {k fallback : α} (not_mem : k ∉ m₂) :
    (m₁ ∩ m₂).getKeyD k fallback = fallback := by
  revert not_mem
  exact m₁.inductionOn₂ m₂ fun _ _ h => DHashMap.getKeyD_inter_of_not_mem_right h

end Inter
end ExtDHashMap
