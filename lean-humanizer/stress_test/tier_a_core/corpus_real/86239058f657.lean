import Init.Data.Nat.Simproc

namespace Nat.Simproc

theorem lhs_eq_add_gt (a : Nat) {b c : Nat} (h : c > a) : (a = b + c) = False := by
  rw [@Eq.comm Nat a (b + c)]
  exact add_eq_gt b h

end Nat.Simproc
