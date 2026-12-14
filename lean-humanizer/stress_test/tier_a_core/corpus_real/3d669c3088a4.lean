import Init.Data.BitVec.Lemmas

open Std
set_option linter.missingDocs true
namespace BitVec

theorem lhs_fill_true {w : Nat} : fill w true = allOnes w := by
  simp [fill_eq]

end BitVec
