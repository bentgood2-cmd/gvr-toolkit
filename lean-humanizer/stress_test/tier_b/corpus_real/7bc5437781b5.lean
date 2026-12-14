import Mathlib.GroupTheory.FreeGroup.CyclicallyReduced

open List
universe u
variable {α : Type u}
namespace FreeGroup
variable {L L₁ L₂ L₃ : List (α × Bool)}
namespace IsCyclicallyReduced
end IsCyclicallyReduced
namespace reduceCyclically
variable [DecidableEq α]

theorem lhs_isCyclicallyReduced (h : IsReduced L) : IsCyclicallyReduced (reduceCyclically L) := by
  induction L using List.bidirectionalRec
  case nil => simp
  case singleton => simp
  case cons_append a l b ih =>
    rw [reduceCyclically.cons_append]
    split
    case isTrue => exact ih (h.infix ⟨[a], [b], rfl⟩)
    case isFalse h' =>
      rw [isCyclicallyReduced_cons_append_iff]
      exact ⟨h, by simpa using h'⟩

end reduceCyclically
end FreeGroup
