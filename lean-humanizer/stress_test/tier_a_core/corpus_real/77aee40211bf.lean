import Init.Data.Range.Polymorphic.NatLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Nat
end Std.PRange.Nat
namespace Nat
open Std Std.PRange Std.PRange.Nat

theorem lhs_toList_roc_succ_right_eq_cons_map {m n : Nat} (h : m ≤ n) :
    (m<...=(n + 1)).toList = (m + 1) :: (m<...=n).toList.map (· + 1) := by
  simp [toList_roc_eq_toList_rco, toList_rco_succ_right_eq_cons_map, h]

end Nat
