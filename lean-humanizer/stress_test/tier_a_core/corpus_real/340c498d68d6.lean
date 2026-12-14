import Init.Data.BitVec.Lemmas

open Std
set_option linter.missingDocs true
namespace BitVec

theorem lhs_add_right_inj {x y : BitVec w} (z : BitVec w) : (z + x = z + y) ↔ x = y := by
  simp [BitVec.add_comm z]

end BitVec
