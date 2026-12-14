import Mathlib.Analysis.Convex.StdSimplex

open Set Convex Bornology Convexity
section OrderedSemiring
variable (𝕜) (ι : Type*) [Semiring 𝕜] [PartialOrder 𝕜] [Fintype ι]
variable {ι}
variable [DecidableEq ι] [ZeroLEOneClass 𝕜]
variable [IsOrderedRing 𝕜]
set_option linter.overlappingInstances false
end OrderedSemiring
section OrderedRing
variable (𝕜) [Ring 𝕜] [PartialOrder 𝕜] [IsOrderedRing 𝕜]
end OrderedRing
section Field
variable (R : Type*) (ι : Type*) [Field R] [LinearOrder R] [IsStrictOrderedRing R] [Fintype ι]
variable {ι R}
end Field
section GeneralTopology
variable (𝕜 ι : Type*) [Fintype ι]
  [TopologicalSpace 𝕜] [Semiring 𝕜] [PartialOrder 𝕜] [OrderClosedTopology 𝕜] [ContinuousAdd 𝕜]
end GeneralTopology
section Topology
variable {ι : Type*} [Fintype ι]
variable (ι)
variable {ι}
end Topology
namespace stdSimplex
variable {S : Type*} [Semiring S] [PartialOrder S]
  {X Y Z : Type*} [Fintype X] [Fintype Y] [Fintype Z]
section
variable [IsOrderedRing S]

theorem lhs_map_id_apply (x : stdSimplex S X) : map id x = x := by
  aesop

end
end stdSimplex
