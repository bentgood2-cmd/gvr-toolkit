import Mathlib.Data.List.Indexes

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v
open Function
namespace List
variable {α : Type u} {β : Type v}
section MapIdx

theorem lhs_mapIdx_eq_ofFn (l : List α) (f : ℕ → α → β) :
    l.mapIdx f = ofFn fun i : Fin l.length ↦ f (i : ℕ) (l.get i) := by
  induction l generalizing f with
  | nil => simp
  | cons _ _ IH => simp [IH]

end MapIdx
end List
