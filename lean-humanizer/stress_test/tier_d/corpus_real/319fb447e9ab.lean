import Mathlib.Order.WellFounded

variable {α β γ : Type*}
namespace WellFounded
variable {r r' : α → α → Prop}
open scoped Function in -- required for scoped `on` notation

theorem lhs_isWellOrder_iff_exists_not_lt_and_eq_or_gt :
    IsWellOrder α r ↔ ∀ s : Set α, s.Nonempty → ∃ m ∈ s, ∀ x ∈ s, ¬r x m ∧ (m = x ∨ r m x) := by
  refine ⟨fun h s hs ↦ ?_, fun h ↦ { wf := ?_, trichotomous a b := ?_ }⟩
  · grind [h.wf.has_min, trichotomous_of r]
  · grind [h {a, b} <| by simp]
  · grind [wellFounded_iff_has_min]

end WellFounded
