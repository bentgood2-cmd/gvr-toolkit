import Mathlib.Data.FinEnum

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v
open Finset
namespace FinEnum
variable {α : Type u} {β : α → Type v}
open Function
section ULift
variable [FinEnum α] (a : α) (a' : ULift α) (i : Fin (card α))
end ULift

theorem Finset.lhs_mem_enum [DecidableEq α] (s : Finset α) (xs : List α) :
    s ∈ Finset.enum xs ↔ ∀ x ∈ s, x ∈ xs := by
  induction xs generalizing s with
  | nil => simp [enum, eq_empty_iff_forall_notMem]
  | cons x xs ih =>
      simp only [enum, List.bind_eq_flatMap, List.mem_flatMap, List.mem_cons,
        List.not_mem_nil, or_false, ih]
      refine ⟨by aesop, fun hs => ⟨s.erase x, ?_⟩⟩
      simp only [or_iff_not_imp_left] at hs
      simp +contextual [eq_comm (a := s), or_iff_not_imp_left, hs]

end FinEnum
