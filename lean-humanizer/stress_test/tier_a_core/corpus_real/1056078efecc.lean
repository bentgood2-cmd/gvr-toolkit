import Init.Data.Range.Polymorphic.IntLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Int
end Std.PRange.Int
namespace Int
open Std Std.PRange Std.PRange.Int

theorem lhs_toList_roo_eq_nil {m n : Int} (h : n ≤ m + 1) :
    (m<...n).toList = [] := by
  simp [h]

end Int
