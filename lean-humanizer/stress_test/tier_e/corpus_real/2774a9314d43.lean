import Mathlib.Analysis.SpecialFunctions.Exp

noncomputable section
open Asymptotics Bornology Finset Filter Function Metric Set Topology
open scoped Nat
namespace Complex
variable {z y x : ℝ}
end Complex
section ComplexContinuousExpComp
variable {α : Type*}
open Complex
variable [TopologicalSpace α] {f : α → ℂ} {s : Set α} {x : α}
end ComplexContinuousExpComp
namespace Real
end Real
section RealContinuousExpComp
variable {α : Type*}
open Real
variable [TopologicalSpace α] {f : α → ℝ} {s : Set α} {x : α}
end RealContinuousExpComp
namespace Real
variable {α : Type*} {x y : ℝ} {l : Filter α}

theorem lhs_tendsto_exp_atTop : Tendsto exp atTop atTop := by
  have A : Tendsto (fun x : ℝ => x + 1) atTop atTop :=
    tendsto_atTop_add_const_right atTop 1 tendsto_id
  have B : ∀ᶠ x in atTop, x + 1 ≤ exp x := eventually_atTop.2 ⟨0, fun x _ => add_one_le_exp x⟩
  exact tendsto_atTop_mono' atTop B A

end Real
end
