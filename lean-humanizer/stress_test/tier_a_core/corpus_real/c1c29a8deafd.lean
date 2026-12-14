import Init.Data.UInt.Basic

open Std
set_option linter.missingDocs true
open Nat

theorem USize.lhs_le_size : 2 ^ 32 ≤ USize.size := by cases USize.size_eq <;> simp_all

