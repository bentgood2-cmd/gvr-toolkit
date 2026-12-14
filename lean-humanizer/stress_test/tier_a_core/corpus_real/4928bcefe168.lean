import Init.Data.SInt.Lemmas

open Std

theorem Int64.lhs_neg_inj {a b : Int64} : -a = -b ↔ a = b := by simp [← Int64.toBitVec_inj]

