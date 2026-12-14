import Mathlib.Order.Interval.Set.Nat

set_option doc.verso true
set_option doc.verso.suggestions false
namespace Set

theorem lhs_ncard_Iic_nat (b : ℕ) : (Iic b).ncard = b + 1 := by
  simpa [← Set.ncard_coe_finset] using Nat.card_Iic b

end Set
