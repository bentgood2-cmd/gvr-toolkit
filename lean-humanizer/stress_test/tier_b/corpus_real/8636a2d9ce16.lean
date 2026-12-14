import Mathlib.Analysis.Distribution.Support

variable {ι α β E F V : Type*}
open scoped Topology
namespace Distribution
section IsVanishingOn
variable [FunLike F α β] [TopologicalSpace α] [Zero β]
variable {f : F → V} {s s₁ s₂ : Set α}
section Zero
variable [Zero V]
end Zero
end IsVanishingOn
section dsupport
section Zero
variable [FunLike F α β] [TopologicalSpace α] [Zero β] [Zero V]
variable {f g : F → V} {s : Set α}
end Zero
end dsupport
section normed
variable [FunLike F α β] [PseudoMetricSpace α] [Zero β] [Zero V]
variable {f : F → V}
end normed
open SchwartzMap Distribution TemperedDistribution
namespace TemperedDistribution
variable [NormedAddCommGroup E] [NormedAddCommGroup F] [NormedSpace ℝ E] [NormedSpace ℂ F]
variable {f : 𝓢'(E, F)} {s : Set E}
namespace IsVanishingOn
open scoped Topology
open LineDeriv

theorem _root_.TemperedDistribution.lhs_isVanishingOn_delta (x : E) :
    IsVanishingOn (TemperedDistribution.delta x) {x}ᶜ := by
  intro u hu
  rw [Set.subset_compl_singleton_iff] at hu
  apply image_eq_zero_of_notMem_tsupport hu

end IsVanishingOn
end TemperedDistribution
end Distribution
