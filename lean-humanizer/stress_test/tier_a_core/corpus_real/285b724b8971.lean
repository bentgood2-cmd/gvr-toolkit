import Std.Data.HashMap.Lemmas

set_option linter.missingDocs true
set_option autoImplicit false
universe u v w w'
variable {α : Type u} {β : Type v} {γ : Type w} {δ : Type w'} {_ : BEq α} {_ : Hashable α}
namespace Std.HashMap
section
variable {m : HashMap α β}
section monadic
variable {m : HashMap α β} {δ : Type w} {m' : Type w → Type w'}
end monadic
variable {ρ : Type w} [ForIn Id ρ (α × β)]
section
variable {β : Type v} {m₁ m₂ : HashMap α β} [BEq β]
end
section Union
variable {β : Type v}
variable (m₁ m₂ : HashMap α β)
variable {m₁ m₂}
end Union
section Inter
variable {β : Type v}
variable {m₁ m₂ : HashMap α β}
end Inter
section Diff
variable {β : Type v}
variable {m₁ m₂ : HashMap α β}
end Diff
variable {m : HashMap α Unit}
variable {ρ : Type w} [ForIn Id ρ α]
end
section
end
section Alter
variable {m : HashMap α β}
end Alter
section Modify
variable {m : HashMap α β}
end Modify
namespace Equiv
variable {m m₁ m₂ m₃ : HashMap α β}
end Equiv
section Equiv
variable {m m₁ m₂ : HashMap α β}
end Equiv
section filterMap
variable {m : HashMap α β}

theorem lhs_getElem_filterMap_p [LawfulBEq α]
    {f : α → β → Option γ} {k : α} {h} :
    (m.filterMap f)[k]'h =
      (f k (m[k]'(mem_of_mem_filterMap h))).get (by simpa using isSome_apply_of_mem_filterMap h) := by
  simp [getElem_filterMap]

end filterMap
end Std.HashMap
