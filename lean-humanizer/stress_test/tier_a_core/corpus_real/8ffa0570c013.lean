import Init.Data.Range.Polymorphic.NatLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Nat
end Std.PRange.Nat
namespace Nat
open Std Std.PRange Std.PRange.Nat

theorem lhs_toList_rcc_eq_toList_rco {m n : Nat} :
    (m...=n).toList = (m...(n + 1)).toList := by
  simp [Rcc.toList_eq_toList_rco]

end Nat
