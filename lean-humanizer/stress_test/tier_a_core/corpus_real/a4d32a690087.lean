import Init.Data.BitVec.Lemmas

open Std
set_option linter.missingDocs true
namespace BitVec

theorem lhs_cpop_reverse (x : BitVec w) :
    x.reverse.cpop = x.cpop := by
  induction w
  · case zero =>
    simp [cpop, reverse]
  · case succ w ihw =>
    rw [← concat_reverse_setWidth_msb_eq_reverse, cpop_concat, ihw, ← cpop_cons]
    simp

end BitVec
