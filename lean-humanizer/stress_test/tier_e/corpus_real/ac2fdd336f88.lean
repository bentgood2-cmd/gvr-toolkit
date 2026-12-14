import Mathlib.Topology.Sets.CompactOpenCovered

open TopologicalSpace Opens
namespace IsCompactOpenCovered
variable {S ι : Type*} {X : ι → Type*} {f : ∀ i, X i → S} [∀ i, TopologicalSpace (X i)] {U : Set S}

theorem lhs_of_biUnion_eq_of_finite (s : Set (Set S)) (hs : ⋃ t ∈ s, t = U) (hf : s.Finite)
    (H : ∀ t ∈ s, IsCompactOpenCovered f t) : IsCompactOpenCovered f U := by
  have := hf.to_subtype
  exact of_iUnion_eq_of_finite (fun i : s ↦ i.1) (by simpa) (by simpa)

end IsCompactOpenCovered
