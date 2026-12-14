import Init.Data.Range.Polymorphic.IntLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Int
end Std.PRange.Int
namespace Int
open Std Std.PRange Std.PRange.Int

theorem lhs_getElem_q_toList_rcc {m n : Int} {i : Nat} :
    (m...=n).toList[i]? = if i < (n + 1 - m).toNat then some (m + i) else none := by
  simp [toList_rcc_eq_toList_rco, getElem?_toList_rco]

end Int
