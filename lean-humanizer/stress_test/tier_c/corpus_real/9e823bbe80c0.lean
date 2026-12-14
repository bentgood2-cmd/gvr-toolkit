import Mathlib.Algebra.Group.WithOne.Defs

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v w
variable {α : Type u}
namespace WithOne

theorem lhs_unoneD_eq_unoneD_iff {d : α} {x y : WithOne α} :
    unoneD d x = unoneD d y ↔ x = y ∨ x = d ∧ y = 1 ∨ x = 1 ∧ y = d := by
  induction y <;> simp [unoneD_eq_iff, or_comm]

end WithOne
