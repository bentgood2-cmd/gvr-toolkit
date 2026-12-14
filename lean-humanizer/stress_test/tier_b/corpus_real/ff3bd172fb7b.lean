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

theorem lhs_exists_subset_or_subset_of_two_mul_lt_card [DecidableEq α] {X Y : Finset α} {n : ℕ}
    (hXY : 2 * n < #(X ∪ Y)) : ∃ C : Finset α, n < #C ∧ (C ⊆ X ∨ C ⊆ Y) := by
  grind =>
    have : #(X ∪ Y) = #X + #(Y \ X)
    finish

end Finset
