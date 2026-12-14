import Mathlib.Data.Fintype.Sigma

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v
variable {ι α : Type*} {κ : ι → Type*} [Π i, Fintype (κ i)]
open Finset

theorem Set.lhs_biUnion_finsetSigma_univ (s : Finset ι) (f : Sigma κ → Set α) :
    ⋃ ij ∈ s.sigma fun _ ↦ Finset.univ, f ij = ⋃ i ∈ s, ⋃ j, f ⟨i, j⟩ := by aesop

