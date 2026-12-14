import Init.Data.BitVec.Lemmas

open Std
set_option linter.missingDocs true
namespace BitVec

theorem lhs_getElem_zero_ofBool (b : Bool) : (ofBool b)[0] = b := by
  simp

end BitVec
