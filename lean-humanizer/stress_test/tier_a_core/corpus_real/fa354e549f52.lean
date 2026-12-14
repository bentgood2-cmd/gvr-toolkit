import Init.Data.BitVec.Lemmas

open Std
set_option linter.missingDocs true
namespace BitVec

theorem lhs_getLsbD_abs {i : Nat} {x : BitVec w} :
    getLsbD x.abs i = if x.msb then getLsbD (-x) i else getLsbD x i := by
  by_cases h : x.msb <;> simp [BitVec.abs, h]

end BitVec
