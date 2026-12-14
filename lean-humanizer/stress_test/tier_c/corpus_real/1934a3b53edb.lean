import Mathlib.Topology.LocallyClosed

open Set Topology Filter
open scoped Set.Notation
variable {X Y : Type*} [TopologicalSpace X] [TopologicalSpace Y] {s t : Set X} {f : X → Y}
section coborder
end coborder
section IsLocallyClosedAt
end IsLocallyClosedAt
section IsLocallyClosed

theorem IsLocallyClosed.lhs_image {s : Set X} (hs : IsLocallyClosed s)
    {f : X → Y} (hf : IsInducing f) (hf' : IsLocallyClosed (range f)) :
    IsLocallyClosed (f '' s) := by
  obtain ⟨t, ht, rfl⟩ := hf.isLocallyClosed_iff.mp hs
  rw [image_preimage_eq_inter_range]
  exact ht.inter hf'

end IsLocallyClosed
