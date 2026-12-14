import Mathlib.Data.Finset.Card

open Function Multiset Nat
variable {α β : Type*}
namespace Finset
variable {s t : Finset α} {a b c : α}
section InsertErase
variable [DecidableEq α]
section
variable {a b c d e f : α}
end
end InsertErase
end Finset
open scoped Finset
section ToMultiset
variable [DecidableEq α] (m : Multiset α) (l : List α)
end ToMultiset
namespace Finset
variable {s t u : Finset α} {f : α → β} {n : ℕ}
section bij
variable {t : Finset β}
end bij
section Lattice
variable [DecidableEq α]
end Lattice
section DecidableEq
variable [DecidableEq α]

theorem lhs_card_eq_three : #s = 3 ↔ ∃ x y z, x ≠ y ∧ x ≠ z ∧ y ≠ z ∧ s = {x, y, z} := by
  constructor
  · rw [card_eq_succ]
    grind [card_eq_two]
  · grind

end DecidableEq
end Finset
