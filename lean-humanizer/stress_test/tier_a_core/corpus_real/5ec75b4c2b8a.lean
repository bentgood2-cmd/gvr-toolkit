import Init.Data.Range.Polymorphic.IntLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Int
end Std.PRange.Int
namespace Int
open Std Std.PRange Std.PRange.Int

theorem lhs_getElem_b_toList_rco_eq_zero_iff {m n : Int} {i : Nat} :
    (m...n).toList[i]! = 0 ↔ (n - m).toNat ≤ i ∨ (m + i = 0) := by
  simp only [List.getElem!_eq_getElem?_getD, getElem?_toList_rco, Int.default_eq_zero]
  split <;> (simp; omega)

end Int
