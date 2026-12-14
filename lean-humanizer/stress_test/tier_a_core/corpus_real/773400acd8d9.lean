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
end Inter
namespace Const
variable {β : Type v} {m₁ m₂ : DHashMap α (fun _ => β)}
end Const
section Diff
variable (m₁ m₂ : DHashMap α β)
variable {m₁ m₂}
end Diff
namespace Const
variable {β : Type v} {m₁ m₂ : DHashMap α (fun _ => β)}
end Const
namespace Const
variable {β : Type v} {m : DHashMap α (fun _ => β)}
variable {ρ : Type w} [ForIn Id ρ (α × β)]
variable {m : DHashMap α (fun _ => Unit)}
variable {ρ : Type w} [ForIn Id ρ α]
end Const
end DHashMap
namespace DHashMap
namespace Const
variable {β : Type v}

theorem lhs_mem_ofList [EquivBEq α] [LawfulHashable α]
    {l : List (α × β)} {k : α} :
    k ∈ ofList l ↔ (l.map Prod.fst).contains k := by
  simp [← contains_iff_mem]

end Const
end DHashMap
