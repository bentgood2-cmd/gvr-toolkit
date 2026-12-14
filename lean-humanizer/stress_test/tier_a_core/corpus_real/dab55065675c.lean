import Init.Data.Range.Polymorphic.NatLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Nat
end Std.PRange.Nat
namespace Nat
open Std Std.PRange Std.PRange.Nat

theorem lhs_map_add_toList_rio_p {n k : Nat} :
    (*...n).toList.map (k + ·) = (k...(k + n)).toList := by
  simp [toList_rio_eq_toList_rco, map_add_toList_rco']

end Nat
