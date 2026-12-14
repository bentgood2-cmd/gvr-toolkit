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

theorem lhs_lt_norm {α} [IntModule α] [LE α] [LT α] [LawfulOrderLT α] [IsPreorder α] [OrderedAdd α] (ctx : Context α) (lhs rhs : Expr) (p : Poly)
    : norm_cert lhs rhs p → lhs.denote ctx < rhs.denote ctx → p.denote' ctx < 0 := by
  simp [norm_cert]; intro _ h₁; subst p; simp [Expr.denote]
  replace h₁ := add_lt_left h₁ (-rhs.denote ctx)
  simp [← sub_eq_add_neg, sub_self] at h₁
  assumption

end Lean.Grind.Linarith
