import Mathlib.Data.Set.Operations

universe u v w
namespace Set
variable {α : Type u} {β : Type v} {γ : Type w}
section Range
variable {ι : Sort*} {f : ι → α}
end Range

theorem Subtype.lhs_range_coind (f : α → β) {p : β → Prop} (h : ∀ (a : α), p (f a)) :
    range (Subtype.coind f h) = Subtype.val ⁻¹' range f := by
  simp [Set.ext_iff, Subtype.ext_iff]

end Set
