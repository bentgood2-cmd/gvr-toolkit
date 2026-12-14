import Init.Data.BitVec.Lemmas

open Std
set_option linter.missingDocs true
namespace BitVec

theorem lhs_le_zero_iff {x : BitVec w} : x ≤ 0#w ↔ x = 0#w := by
  constructor
  · intro h
    have : x ≥ 0 := BitVec.not_lt.mp not_lt_zero
    exact Eq.symm (BitVec.le_antisymm this h)
  · simp_all

end BitVec
