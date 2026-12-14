import Mathlib.Topology.DiscreteSubset

open Set Filter Function Topology
variable {X Y Z : Type*} [TopologicalSpace X] {s : Set X} [TopologicalSpace Y] {f : X → Y}
  {g₁ g₂ : X → Z}
section cofinite_cocompact
end cofinite_cocompact
section codiscrete_filter

theorem Filter.lhs_codiscreteWithin_mono {s₁ : Set X} (hs : s₁ ⊆ s) :
    codiscreteWithin s₁ ≤ codiscreteWithin s := by
  refine (biSup_mono hs).trans <| iSup₂_mono fun _ _ ↦ ?_
  gcongr

end codiscrete_filter
