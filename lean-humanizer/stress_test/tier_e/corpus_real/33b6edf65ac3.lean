import Mathlib.Algebra.Order.Floor.Extended

open Set
open scoped ENNReal NNReal
namespace ENat
variable {r s : ℝ≥0∞} {n : ℕ∞}

theorem lhs_le_floor : n ≤ ⌊r⌋ₑ ↔ n ≤ r := by cases r <;> cases n <;> simp [Nat.le_floor_iff]

end ENat
