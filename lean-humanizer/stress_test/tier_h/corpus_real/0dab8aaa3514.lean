import Mathlib.Topology.Bornology.Constructions

open Set Filter Bornology Function
open Filter
variable {α β ι : Type*} {X : ι → Type*} [Bornology α] [Bornology β]
  [∀ i, Bornology (X i)]
namespace Bornology
variable {s : Set α} {t : Set β} {S : ∀ i, Set (X i)}
end Bornology
open Bornology

theorem lhs_boundedSpace_induced_iff {α β : Type*} [Bornology β] {f : α → β} :
    @BoundedSpace α (Bornology.induced f) ↔ IsBounded (range f) := by
  rw [← @isBounded_univ, isBounded_induced, image_univ]

