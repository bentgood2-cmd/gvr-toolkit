import Init.Data.Int.Linear

namespace Int.Internal.Linear
set_option allowUnsafeReducibility true
attribute [local simp] Int.add_comm Int.add_assoc Int.add_left_comm Int.add_mul Int.mul_add
attribute [local simp] Poly.insert Poly.denote Poly.norm Poly.addConst
attribute [local simp] Poly.denote_addConst
attribute [local simp] Poly.denote_insert
attribute [local simp] Poly.denote_norm
attribute [local simp] Poly.denote_append

theorem Poly.lhs_denote_combine_p (ctx : Context) (fuel : Nat) (p₁ p₂ : Poly) : (p₁.combine' fuel p₂).denote ctx = p₁.denote ctx + p₂.denote ctx := by
  fun_induction p₁.combine' fuel p₂ <;>
    simp_all +zetaDelta [denote, ← Int.add_mul]

end Int.Internal.Linear
