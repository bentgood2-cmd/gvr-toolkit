import Init.Data.Range.Polymorphic.IntLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Int
end Std.PRange.Int
namespace Int
open Std Std.PRange Std.PRange.Int

theorem lhs_getElem_q_toArray_roo_eq_none {m n : Int} {i : Nat} (h : (n - (m + 1)).toNat ≤ i) :
    (m<...n).toArray[i]? = none := by
  simp [h, toArray_roo_eq_toArray_rco]

end Int
