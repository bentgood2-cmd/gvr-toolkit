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

theorem lhs_dvd_le_tight_p {d p b₁ b₂ : Int} (hd : d > 0) (h₁ : d ∣ p + b₁) (h₂ : p + b₂ ≤ 0)
    : p + (b₁ - d*((b₁-b₂) / d)) ≤ 0 := by
  have ⟨k, h⟩ := h₁
  replace h₁ : p = d*k - b₁ := by
    replace h := congrArg (· - b₁) h
    simp only [Int.add_sub_cancel] at h
    assumption
  replace h₂ : d*k - b₁ + b₂ ≤ 0 := by
    rw [h₁] at h₂; assumption
  have : d*k ≤ b₁ - b₂ := by
    rw [Int.sub_eq_add_neg, Int.add_assoc, Lean.Omega.Int.add_le_zero_iff_le_neg,
        Int.neg_add, Int.neg_neg, Int.add_neg_eq_sub] at h₂
    assumption
  replace this : k ≤ (b₁ - b₂)/d := by
    rw [Int.mul_comm] at this; exact Int.le_ediv_of_mul_le hd this
  replace this := Int.mul_le_mul_of_nonneg_left this (Int.le_of_lt hd)
  rw [←h] at this
  replace this := Int.sub_nonpos_of_le this
  rw [Int.add_sub_assoc] at this
  exact this

end Int.Internal.Linear
