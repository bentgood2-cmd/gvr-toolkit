import Init.Data.Range.Polymorphic.IntLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Int
end Std.PRange.Int
namespace Int
open Std Std.PRange Std.PRange.Int

theorem lhs_getElem_q_toArray_rco_eq_some {m n : Int} {i : Nat} (h : i < (n - m).toNat) :
    (m...n).toArray[i]? = some (m + i) := by
  simp [h]

end Int
