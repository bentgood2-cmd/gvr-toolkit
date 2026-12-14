import Init.Data.Nat.Internal.Linear

namespace Nat.Internal.Linear
set_option allowUnsafeReducibility true
attribute [local simp] Nat.add_comm Nat.add_assoc Nat.add_left_comm Nat.right_distrib Nat.left_distrib Nat.mul_assoc Nat.mul_comm
attribute [local simp] Poly.denote Expr.denote Poly.insert Poly.norm Poly.norm.go Poly.cancelAux
attribute [local simp] Poly.denote_insert
attribute [local simp] Poly.denote_norm_go
attribute [local simp] Poly.denote_sort
attribute [local simp] Poly.denote_append
attribute [local simp] Poly.denote_cons
attribute [local simp] Poly.denote_reverse
attribute [local simp] Poly.denote_eq_cancel_eq
attribute [local simp] Poly.denote_le_cancel_eq

theorem Expr.lhs_denote_toPoly (ctx : Context) (e : Expr) : e.toPoly.denote ctx = e.denote ctx := by
  simp [toPoly, Expr.denote_toPoly_go]

end Nat.Internal.Linear
