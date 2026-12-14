import Mathlib.Topology.Algebra.InfiniteSum.Order

open Finset Filter Function
variable {ι κ α : Type*} {L : SummationFilter ι}
section Preorder
variable [Preorder α] [CommMonoid α] [TopologicalSpace α] {a c : α} {f : ι → α}
end Preorder
section OrderedCommMonoid
variable [CommMonoid α] [Preorder α] [IsOrderedMonoid α]
  [TopologicalSpace α] [OrderClosedTopology α] {f g : ι → α}
  {a a₁ a₂ : α}
end OrderedCommMonoid
section OrderedCommGroup
variable [CommGroup α] [PartialOrder α] [IsOrderedMonoid α]
  [TopologicalSpace α] [IsTopologicalGroup α]
  [OrderClosedTopology α] {f g : ι → α} {a₁ a₂ : α} {i : ι}
end OrderedCommGroup
section WithZero
variable [CommMonoidWithZero α] [TopologicalSpace α] [Preorder α] [ZeroLEOneClass α]
  [PosMulMono α] [ClosedIciTopology α]
end WithZero
section CanonicallyOrderedMul
variable [CommMonoid α] [PartialOrder α] [IsOrderedMonoid α]
  [CanonicallyOrderedMul α] [TopologicalSpace α]
  [OrderClosedTopology α] {f : ι → α} {a : α}
end CanonicallyOrderedMul
section CompleteLattice
variable [AddCommMonoid α] [CompleteLattice α] [CanonicallyOrderedAdd α] [TopologicalSpace α]
  [SupConvergenceClass α] {ι' : Type*} {f g : ι → α} {s t : Set ι} {x : α} {i j : ι}
open CompleteLattice Set
variable [T2Space α]
variable [ContinuousAdd α]
variable [T3Space α]
variable [IsOrderedAddMonoid α] [OrderClosedTopology α]
variable [ContinuousAdd α] [T3Space α]

theorem lhs_tsum_iUnion_eq_tsum (f : ι → α) (t : ι' → Set ι) (ht : Pairwise (Disjoint on t)) :
    ∑' x : ⋃ i, t i, f x = ∑' i, ∑' x : t i, f x := by
  calc ∑' x : ⋃ i, t i, f x = ∑' x : Σ i, t i, f x.2 :=
    (tsum_comp_eq_tsum_of_bijective (sigmaToiUnion_bijective t (fun _ _ hij ↦ ht hij)) _).symm
    _ = _ := tsum_sigma' _

end CompleteLattice
