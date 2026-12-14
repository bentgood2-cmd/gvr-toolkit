import Init.Data.SInt.Lemmas

open Std

theorem Int16.lhs_ofInt_sub (a b : Int) : Int16.ofInt (a - b) = Int16.ofInt a - Int16.ofInt b := by
  simp [Int16.ofInt_eq_iff_bmod_eq_toInt]

