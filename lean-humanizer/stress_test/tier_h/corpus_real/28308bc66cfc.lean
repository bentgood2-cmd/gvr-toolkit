import Mathlib.Analysis.SpecialFunctions.Log.ERealExp

namespace EReal
open scoped ENNReal
section Definition

theorem lhs_exp_eq_zero_iff {x : EReal} : exp x = 0 ↔ x = ⊥ := by
  induction x <;> simp [Real.exp_pos]

end Definition
end EReal
