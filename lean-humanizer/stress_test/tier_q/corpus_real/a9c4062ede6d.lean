import Mathlib.Algebra.Order.Group.Unbundled.Int

open Nat
namespace Int

theorem lhs_natAbs_sub_pos_iff {i j : ℤ} : 0 < natAbs (i - j) ↔ i ≠ j := by
  grind

end Int
