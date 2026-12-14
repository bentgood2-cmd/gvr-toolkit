import Mathlib.Topology.UniformSpace.Cauchy

universe u v
open Filter Function TopologicalSpace Set UniformSpace
open scoped Topology Uniformity SetRel
variable {α : Type u} {β : Type v} [uniformSpace : UniformSpace α]
namespace DiscreteUniformity
variable [DiscreteUniformity α]
end DiscreteUniformity

theorem Filter.lhs_totallyBounded_biSup {ι : Type*} {I : Set ι} (hI : I.Finite) {f : ι → Filter α} :
    (⨆ i ∈ I, f i).TotallyBounded ↔ ∀ i ∈ I, (f i).TotallyBounded := by
  have := hI.to_subtype
  rw [iSup_subtype', totallyBounded_iSup, Subtype.forall]

