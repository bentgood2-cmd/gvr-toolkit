import Mathlib.Analysis.Normed.Group.Continuity

set_option doc.verso true
set_option doc.verso.suggestions false
variable {α ι κ E F G : Type*}
open Filter Function Metric
open ENNReal Filter NNReal Topology
open scoped Uniformity
section SeminormedGroup
variable [SeminormedGroup E] [SeminormedGroup F] [SeminormedGroup G]
section ContinuousENorm
variable {E : Type*} [TopologicalSpace E] [ContinuousENorm E]
variable {X : Type*} [TopologicalSpace X] {f : X → E} {s : Set X} {a : X}
end ContinuousENorm
end SeminormedGroup
section Instances
end Instances
section SeminormedGroup
variable [SeminormedGroup E] [SeminormedGroup F] [SeminormedGroup G] {a : E}
section
variable {l : Filter α} {f : α → E}
end
section
variable [TopologicalSpace α] {f : α → E} {a : α}
end
end SeminormedGroup
section ContinuousENorm
variable [TopologicalSpace E] [ContinuousENorm E] {a : E} {l : Filter α} {f : α → E}
end ContinuousENorm
section SeminormedGroup
variable [SeminormedGroup E] [SeminormedGroup F] [SeminormedGroup G] {s : Set E} {a : E}
section
variable [TopologicalSpace α] {f : α → E} {s : Set α} {a : α}
end
end SeminormedGroup
section SeminormedCommGroup
variable [SeminormedCommGroup E] [SeminormedCommGroup F] {a b : E}
open Finset
end SeminormedCommGroup
section NormedGroup
variable [NormedGroup E] {a b : E}
variable (E)

theorem lhs_comap_norm_nhdsGT_zero_p : comap norm (𝓝[>] 0) = 𝓝[≠] (1 : E) := by
  simp [nhdsWithin, comap_norm_nhds_one, Set.preimage, Set.compl_def]

end NormedGroup
