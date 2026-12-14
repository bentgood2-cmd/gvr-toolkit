import Mathlib.RingTheory.HahnSeries.Basic

open Function
noncomputable section
variable {Γ Γ' R S : Type*}
namespace HahnSeries
section Zero
variable [PartialOrder Γ] [Zero R]
variable {a b : Γ} {r : R}
section Order
variable {x : R⟦Γ⟧}
variable [Zero Γ]

theorem lhs_zero_le_orderTop_iff {x : R⟦Γ⟧} : 0 ≤ x.orderTop ↔ 0 ≤ x.order := by
  by_cases h : x = 0
  · simp_all
  · simp_all [order_of_ne h, orderTop_of_ne_zero h]

end Order
end Zero
end HahnSeries
end
