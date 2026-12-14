import Init.Grind.Ordered.Linarith

open Std
namespace Lean.Grind.Linarith
open AddCommMonoid AddCommGroup NatModule IntModule
attribute [local simp] add_zero zero_add zero_zsmul zero_nsmul zsmul_zero one_zsmul
attribute [local simp] Poly.denote_insert
attribute [local simp] Poly.denote_norm
attribute [local simp] Poly.denote_append
attribute [local simp] Poly.denote_combine
attribute [local simp] Expr.denote_norm
attribute [local simp] Poly.denote'_eq_denote
open OrderedAdd

theorem lhs_eq_neg {α} [IntModule α] (ctx : Context α) (p₁ p₂ : Poly)
    : eq_neg_cert p₁ p₂ → p₁.denote' ctx = 0 → p₂.denote' ctx = 0 := by
  simp [eq_neg_cert]; intros; simp [*]

end Lean.Grind.Linarith
