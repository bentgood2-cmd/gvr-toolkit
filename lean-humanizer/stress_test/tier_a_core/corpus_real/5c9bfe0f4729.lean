import Init.Data.SInt.Lemmas

open Std

theorem Int8.lhs_ne_of_lt {a b : Int8} : a < b → a ≠ b := by
  simpa [Int8.lt_iff_toInt_lt, ← Int8.toInt_inj] using Int.ne_of_lt

