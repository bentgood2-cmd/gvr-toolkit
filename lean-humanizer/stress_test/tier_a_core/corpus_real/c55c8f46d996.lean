import Init.Data.Range.Polymorphic.NatLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Nat
end Std.PRange.Nat
namespace Nat
open Std Std.PRange Std.PRange.Nat

theorem lhs_toArray_roo_succ_right_eq_append_map {m n : Nat} (h : m < n) :
    (m<...(n + 1)).toArray = #[m + 1] ++ (m<...n).toArray.map (· + 1) := by
  simp [toArray_roo_eq_toArray_rco, toArray_rco_succ_right_eq_append_map h]

end Nat
