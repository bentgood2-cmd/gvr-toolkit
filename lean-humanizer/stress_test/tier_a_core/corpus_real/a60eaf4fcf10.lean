import Init.Data.Range.Polymorphic.NatLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Nat
end Std.PRange.Nat
namespace Nat
open Std Std.PRange Std.PRange.Nat

theorem lhs_map_add_toList_rcc_p {m n k : Nat} :
    (m...=n).toList.map (k + ·) = ((k + m)...=(k + n)).toList := by
  simp [toList_rcc_eq_toList_rco, map_add_toList_rco', ← Nat.add_assoc]

end Nat
