import Init.Data.BitVec.Lemmas

open Std
set_option linter.missingDocs true
namespace BitVec

theorem lhs_and_zero {x : BitVec w} : x &&& 0#w = 0#w := by
  ext i
  simp

end BitVec
