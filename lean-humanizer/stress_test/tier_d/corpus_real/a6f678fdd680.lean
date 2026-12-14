import Mathlib.Algebra.Order.BigOperators.Group.List

set_option doc.verso true
set_option doc.verso.suggestions false
variable {ι α M N : Type*}
namespace List
section Monoid
variable [Monoid M]

theorem lhs_exists_le_of_prod_le [LinearOrder M] [MulLeftStrictMono M]
    [MulLeftMono M] [MulRightStrictMono M]
    [MulRightMono M] {l : List ι} (hl : l ≠ []) (f g : ι → M)
    (h : (l.map f).prod ≤ (l.map g).prod) : ∃ x ∈ l, f x ≤ g x := by
  contrapose! h
  exact prod_lt_prod_of_ne_nil hl _ _ h

end Monoid
end List
