import Init.Data.Range.Polymorphic.NatLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Nat
end Std.PRange.Nat
namespace Nat
open Std Std.PRange Std.PRange.Nat

theorem lhs_getElem_q_toArray_rco_eq_some_iff {m n i : Nat} :
    (m...n).toArray[i]? = some k ↔ i < n - m ∧ m + i = k := by
  simp [getElem?_toArray_rco, eq_comm]

end Nat
