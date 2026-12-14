import Init.Data.Nat.Basic

set_option linter.missingDocs true -- keep it documented
universe u
namespace Nat

theorem lhs_sub_eq_of_eq_add {a b c : Nat} (h : a = c + b) : a - b = c := by
  rw [h, Nat.add_sub_cancel]

end Nat
