import Mathlib.RingTheory.MvPowerSeries.Order

namespace MvPowerSeries
noncomputable section
open ENat Finsupp Finset
variable {σ R : Type*} [Semiring R]
section WeightedOrder
variable (w : σ → ℕ) {f g : MvPowerSeries σ R}
section
variable {S : Type*} [Semiring S]
end
section Ring
variable {R : Type*} [Ring R] {f g : MvPowerSeries σ R}
end Ring
end WeightedOrder
section Order
variable {f g : MvPowerSeries σ R}

theorem lhs_order_le {d : σ →₀ ℕ} (h : coeff d f ≠ 0) : f.order ≤ degree d := by
  rw [degree_eq_weight_one]
  exact weightedOrder_le _ h

end Order
end
end MvPowerSeries
