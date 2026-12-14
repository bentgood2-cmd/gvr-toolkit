import Mathlib.Algebra.Order.GroupWithZero.Canonical

variable {α β : Type*}
section LinearOrderedCommMonoidWithZero
variable [LinearOrderedCommMonoidWithZero α] {a b : α} {n : ℕ}
end LinearOrderedCommMonoidWithZero
section LinearOrderedCommGroupWithZero
variable [LinearOrderedCommGroupWithZero α] {a b c d : α} {n : ℕ}
end LinearOrderedCommGroupWithZero
namespace WithZero
section Bot
end Bot
section LE
variable [LE α] {x y : WithZero α} {a b : α}
end LE
section LT
variable [LT α] {x y : WithZero α} {a b : α}
end LT
section Preorder
variable [Preorder α] [Preorder β] {x y : WithZero α} {a b : α}
section Multiplicative
open Multiplicative
end Multiplicative
end Preorder
section PartialOrder
variable [PartialOrder α]
end PartialOrder
section Lattice
end Lattice
section LinearOrder
variable [LinearOrder α] {a b c : α} {x y : WithZero α}
end LinearOrder
variable {G : Type*} [Preorder G] {a b : G}
section AddMonoid
variable [AddMonoid G]
end AddMonoid
variable [AddGroup G] {x y : Gᵐ⁰}

theorem lhs_lt_log_iff_exp_lt (hx : x ≠ 0) : a < log x ↔ exp a < x := by
  rw [← log_lt_log exp_ne_zero hx, log_exp]

end WithZero
