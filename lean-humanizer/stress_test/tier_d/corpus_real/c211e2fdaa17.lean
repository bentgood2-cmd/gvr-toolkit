import Mathlib.Topology.Algebra.ValuativeRel.ValuativeTopology

open scoped Topology Uniformity
open Set Filter Valuation ValuativeRel MonoidWithZeroHom ValueGroup₀ ValueGroupWithZero
noncomputable section
variable (R : Type*) [Ring R] [ValuativeRel R]
namespace ValuativeRel
end ValuativeRel
variable {R}
variable {K : Type*} [DivisionRing K] [ValuativeRel K] {Γ₀ : Type*}
  [LinearOrderedCommGroupWithZero Γ₀]
section TopologicalSpace
variable [TopologicalSpace R] (v : Valuation R Γ₀) [v.Compatible]
namespace IsValuativeTopology
variable [IsValuativeTopology R]
end IsValuativeTopology
open IsValuativeTopology
variable [IsValuativeTopology R]
namespace Valuation

theorem lhs_mem_nhds_zero_iff (s : Set R) : s ∈ 𝓝 0 ↔
    ∃ γ : v.ValueGroup₀ˣ, { x | v.restrict x < γ.val } ⊆ s := by
  simp [v.mem_nhds_iff]

end Valuation
end TopologicalSpace
end
