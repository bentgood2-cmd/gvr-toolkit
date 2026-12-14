import Mathlib.Algebra.Order.Floor.Semiring

open Set
variable {R : Type*}
namespace Nat
section LinearOrderedSemiring
variable [Semiring R] [LinearOrder R] [FloorSemiring R] {a b : R} {n : ℕ}
section floor
variable [IsOrderedAddMonoid R] [AddLeftStrictMono R]
end floor
section ceil

theorem lhs_floor_lt_ceil_of_lt_of_pos {a b : R} (h : a < b) (h' : 0 < b) : ⌊a⌋₊ < ⌈b⌉₊ := by
  rcases le_or_gt 0 a with (ha | ha)
  · rw [floor_lt ha]
    exact h.trans_le (le_ceil _)
  · rwa [floor_of_nonpos ha.le, lt_ceil, Nat.cast_zero]

end ceil
end LinearOrderedSemiring
end Nat
