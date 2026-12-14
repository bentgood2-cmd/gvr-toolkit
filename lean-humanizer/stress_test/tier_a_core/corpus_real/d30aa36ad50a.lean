import Init.Data.Range.Polymorphic.NatLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Nat
end Std.PRange.Nat
namespace Nat
open Std Std.PRange Std.PRange.Nat

theorem lhs_toArray_rco_succ_right_eq_append_map {m n : Nat} (h : m ≤ n) :
    (m...(n + 1)).toArray = #[m] ++ (m...n).toArray.map (· + 1) := by
  rw [Rco.toArray_eq_ite_roo, ite_eq_left (Nat.lt_succ_iff.mpr h), Roo.toArray_eq_match_rco]
  simp [toArray_rco_succ_succ]

end Nat
