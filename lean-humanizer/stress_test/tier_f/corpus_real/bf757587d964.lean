import Mathlib.Topology.Path

noncomputable section
open Filter unitInterval Set Function
open scoped Topology
variable {X Y : Type*} [TopologicalSpace X] [TopologicalSpace Y] {x y z : X} {ι : Type*}
namespace Path
variable (γ : Path x y)
open ContinuousMap
attribute [local simp] Iic_def
section Prod
variable {a₁ a₂ a₃ : X} {b₁ b₂ b₃ : Y}
end Prod
section Pi
variable {χ : ι → Type*} [∀ i, TopologicalSpace (χ i)] {as bs cs : ∀ i, χ i}
end Pi

theorem lhs_truncate_zero_zero {a b : X} (γ : Path a b) :
    γ.truncate 0 0 = (Path.refl a).cast (by rw [min_self, γ.extend_zero]) γ.extend_zero := by
  convert γ.truncate_self 0

end Path
end
