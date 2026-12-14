import Init.Data.Range.Polymorphic.NatLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Nat
end Std.PRange.Nat
namespace Nat
open Std Std.PRange Std.PRange.Nat

theorem lhs_toList_rio_succ {n : Nat} :
    (*...(n+1)).toList = (*...n).toList ++ [n] := by
  rw [toList_rio_eq_ite, ite_eq_left (by omega)]
  simp

end Nat
