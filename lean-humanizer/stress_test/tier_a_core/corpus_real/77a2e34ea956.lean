import Init.Grind.Ring.FieldSolver

namespace Lean.Grind.CommRing
open Std
attribute [local instance] Semiring.natCast Ring.intCast

theorem lhs_denote_sub_of_normQ_cert [Field α] [IsCharP α 0] (ctx : Context α) (invs : InvVars) (hok : invs.ok ctx)
    (ainvs : InvAtoms) (hoka : ainvs.ok ctx) (lhs rhs lhs' rhs' : Expr) (h : normQ_cert invs ainvs lhs rhs lhs' rhs') :
    ∃ d : Nat, d ≠ 0 ∧ lhs.denote ctx - rhs.denote ctx = (lhs'.denote ctx - rhs'.denote ctx) * (d : α)⁻¹ := by
  simp only [normQ_cert, beq_iff_eq] at h
  refine ⟨((lhs.sub rhs).toPolyQ invs ainvs).den, Expr.toPolyQ_den_ne_zero (lhs.sub rhs) invs ainvs, ?_⟩
  have h₁ := Expr.denote_toPolyQ ctx (lhs.sub rhs) invs ainvs hok hoka
  have h₂ := Expr.denote_toPoly ctx (lhs'.sub rhs')
  simp only [PolyQ.denote, h] at h₁
  replace h₁ : (lhs'.sub rhs').toPoly.denote ctx * (((lhs.sub rhs).toPolyQ invs ainvs).den : α)⁻¹
      = lhs.denote ctx - rhs.denote ctx := h₁
  replace h₂ : (lhs'.sub rhs').toPoly.denote ctx = lhs'.denote ctx - rhs'.denote ctx := h₂
  rw [← h₁, h₂]

end Lean.Grind.CommRing
