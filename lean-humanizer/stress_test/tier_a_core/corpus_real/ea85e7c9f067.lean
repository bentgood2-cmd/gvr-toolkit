import Init.Grind.Order

namespace Lean.Grind.Order
attribute [local instance] Ring.intCast

theorem lhs_eq_trans_false {p q : Prop} (h₁ : p = q) (h₂ : q = False) : p = False := by
  subst p; simp [*]

end Lean.Grind.Order
