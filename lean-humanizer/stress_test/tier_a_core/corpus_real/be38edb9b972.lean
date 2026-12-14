import Std.Data.DHashMap.Lemmas

open Std.DHashMap.Internal
set_option linter.missingDocs true
set_option autoImplicit false
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {_ : BEq α} {_ : Hashable α}
namespace Std.DHashMap
variable {m : DHashMap α β}
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
end Const
section monadic
variable {m : DHashMap α β} {δ : Type w} {m' : Type w → Type w'}
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
end Const
end monadic
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
end Const
variable {ρ : Type w} [ForIn Id ρ ((a : α) × β a)]
section BEq
variable {m₁ m₂ : DHashMap α β} [LawfulBEq α] [∀ k, BEq (β k)]
end BEq
section
variable {β : Type v} {m₁ m₂ : DHashMap α (fun _ => β)} [BEq β]
end
section Union
variable (m₁ m₂ : DHashMap α β)
variable {m₁ m₂}
end Union
namespace Const
variable {β : Type v} {m₁ m₂ : DHashMap α (fun _ => β)}
end Const
section Inter
variable {m₁ m₂ : DHashMap α β}

theorem lhs_not_mem_inter_of_not_mem_left [EquivBEq α] [LawfulHashable α] {k : α}
    (not_mem : k ∉ m₁) :
    k ∉ m₁ ∩ m₂ := by
  rw [← contains_eq_false_iff_not_mem] at not_mem ⊢
  exact @Raw₀.contains_inter_eq_false_of_contains_eq_false_left _ _ _ _ ⟨m₁.1, m₁.2.size_buckets_pos⟩ ⟨m₂.1, m₂.2.size_buckets_pos⟩ _ _ m₁.2 m₂.2 k not_mem

end Inter
end Std.DHashMap
