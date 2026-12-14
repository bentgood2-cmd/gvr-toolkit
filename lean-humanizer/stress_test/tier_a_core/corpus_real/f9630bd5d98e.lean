import Init.Data.Range.Polymorphic.NatLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Nat
end Std.PRange.Nat
namespace Nat
open Std Std.PRange Std.PRange.Nat

theorem lhs_toList_roo_zero_right_eq_nil {m : Nat} :
    (m<...0).toList = [] := by
  simp

end Nat
