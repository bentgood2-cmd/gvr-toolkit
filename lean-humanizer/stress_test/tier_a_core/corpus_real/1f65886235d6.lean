import Std.Data.HashMap.RawLemmas

set_option linter.missingDocs true
set_option autoImplicit false
universe u v w w'
variable {α : Type u} {β : Type v} {γ : Type w} {δ : Type w'}
namespace Std.HashMap
namespace Raw
variable {m : Raw α β}
variable [BEq α] [Hashable α]
section monadic
variable {m : Raw α β} {δ : Type w} {m' : Type w → Type w'}
end monadic
variable {ρ : Type w} [ForIn Id ρ (α × β)]
section
variable {β : Type v} {m₁ m₂ : Raw α β}
end
section Union
variable {β : Type v}
variable {m₁ m₂ : Raw α β}
end Union
section Inter
variable {β : Type v}
variable {m₁ m₂ : Raw α β}
end Inter
section Diff
variable {β : Type v}
variable {m₁ m₂ : Raw α β}
end Diff
variable {m : Raw α Unit}
variable {ρ : Type w} [ForIn Id ρ α]
end Raw
namespace Raw
variable [BEq α] [Hashable α]
end Raw
namespace Raw
variable [BEq α] [Hashable α] {m : Raw α β}
section Alter
end Alter
section Modify
end Modify
namespace Equiv
section Raw
variable {α : Type u} {β : Type v} {m m₁ m₂ m₃ : Raw α β}
end Raw
variable {m₁ m₂ : Raw α β}
end Equiv
section filterMap
end filterMap
section filter

theorem lhs_getD_filter_p [LawfulBEq α]
    {f : α → β → Bool} {k : α} {fallback : β} (h : m.WF) :
    getD (m.filter f) k fallback = (m[k]?.filter (f k)).getD fallback := by
  simp [getD_filter, h]

end filter
end Raw
end Std.HashMap
