import Init.Data.Int.Linear

namespace Int.Internal.Linear
set_option allowUnsafeReducibility true
attribute [local simp] Int.add_comm Int.add_assoc Int.add_left_comm Int.add_mul Int.mul_add
attribute [local simp] Poly.insert Poly.denote Poly.norm Poly.addConst
attribute [local simp] Poly.denote_addConst
attribute [local simp] Poly.denote_insert
attribute [local simp] Poly.denote_norm
attribute [local simp] Poly.denote_append
attribute [local simp] Poly.denote_combine Poly.denote_combine_mul_k
attribute [local simp] sub_fold neg_fold
attribute [local simp] Poly.div Poly.divAll
attribute [local simp] Poly.divCoeffs Poly.getConst
attribute [local simp] Expr.denote
attribute [local simp] Expr.denote_norm
attribute [local simp] Poly.denote'_eq_denote

theorem lhs_ediv_emod (x y : Int) : -1 * x + y * (x / y) + x % y = 0 := by
  rw [Int.add_assoc, Int.mul_ediv_add_emod x y, Int.add_comm]
  simp
  rw [Int.add_neg_eq_sub, Int.sub_self]

end Int.Internal.Linear
