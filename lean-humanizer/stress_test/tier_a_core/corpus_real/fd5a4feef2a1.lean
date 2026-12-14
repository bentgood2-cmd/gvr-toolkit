import Init.Grind.Order

namespace Lean.Grind.Order
attribute [local instance] Ring.intCast

theorem lhs_eq_trans_true {p q : Prop} (h₁ : p = q) (h₂ : q = True) : p = True := by
  subst p; simp [*]

end Lean.Grind.Order
