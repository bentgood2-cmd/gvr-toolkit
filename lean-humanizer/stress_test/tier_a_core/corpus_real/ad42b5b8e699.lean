import Init.Data.Range.Polymorphic.IntLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Int
end Std.PRange.Int
namespace Int
open Std Std.PRange Std.PRange.Int

theorem lhs_toArray_roc_eq_singleton_append {m n : Int} (h : m < n) :
    (m<...=n).toArray = #[m + 1] ++ ((m + 1)<...=n).toArray := by
  simp; omega

end Int
