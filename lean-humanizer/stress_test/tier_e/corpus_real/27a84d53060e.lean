import Mathlib.Topology.Algebra.ConstMulAction

open Topology Pointwise Filter Set TopologicalSpace
variable {M α β : Type*}
section SMul
variable [TopologicalSpace α] [SMul M α] [ContinuousConstSMul M α]
variable [TopologicalSpace β] {g : β → α} {b : β} {s : Set β}

theorem lhs_set_smul_closure_subset (s : Set M) (t : Set α) : s • closure t ⊆ closure (s • t) := by
  simp only [← iUnion_smul_set]
  exact iUnion₂_subset fun c hc ↦ (smul_closure_subset c t).trans <| closure_mono <|
    subset_biUnion_of_mem (u := (· • t)) hc

end SMul
