import Mathlib.Basic.ENNReal.Basic

open Function Set NNReal
variable {α : Type*}
namespace ENNReal
variable {a b c : ℝ≥0∞} {r p q : ℝ≥0} {n : ℕ}
section Order

theorem lhs_le_of_forall_pos_le_add (h : ∀ ε : ℝ≥0, 0 < ε → b < ∞ → a ≤ b + ε) : a ≤ b := by
  contrapose! h
  rcases lt_iff_exists_add_pos_lt.1 h with ⟨r, hr0, hr⟩
  exact ⟨r, hr0, h.trans_le le_top, hr⟩

end Order
end ENNReal
