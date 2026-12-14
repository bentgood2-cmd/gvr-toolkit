import Mathlib.MeasureTheory.Function.SimpleFunc

noncomputable section
open Set hiding restrict restrict_apply
open Filter ENNReal
open Function (support)
open NNReal ENNReal MeasureTheory
open scoped Topology
namespace MeasureTheory
variable {α β γ δ : Type*}
local infixr:25 " →ₛ " => SimpleFunc
namespace SimpleFunc
section Measurable
variable [MeasurableSpace α]
variable {K : Type*}
section Additive
end Additive
section Star
end Star
section Preorder
variable [Preorder β] {s : Set α} {f f₁ f₂ g g₁ g₂ : α →ₛ β} {hs : MeasurableSet s}
end Preorder
section Restrict
variable [Zero β]
end Restrict
section Approx
section
variable [SemilatticeSup β] [OrderBot β] [Zero β]
end
end Approx
section EApprox
variable {f : α → ℝ≥0∞}
end EApprox
end Measurable
section Measure
variable {m : MeasurableSpace α} {μ ν : Measure α}
end Measure
section FinMeasSupp
open Finset Function
variable {m : MeasurableSpace α} [Zero β] [Zero γ] {μ : Measure α} {f : α →ₛ β}

theorem lhs_finMeasSupp_iff : f.FinMeasSupp μ ↔ ∀ y, y ≠ 0 → μ (f ⁻¹' {y}) < ∞ := by
  classical
  constructor
  · refine fun h y hy => lt_of_le_of_lt (measure_mono ?_) h
    exact fun x hx (H : f x = 0) => hy <| H ▸ Eq.symm hx
  · intro H
    rw [finMeasSupp_iff_support, support_eq]
    exact measure_biUnion_lt_top (finite_toSet _) fun y hy ↦ H y (mem_filter.1 hy).2

end FinMeasSupp
end SimpleFunc
end MeasureTheory
end
