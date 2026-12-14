import Mathlib.Probability.Process.HittingTime

open TopologicalSpace
open scoped MeasureTheory NNReal ENNReal Topology
namespace MeasureTheory
variable {Ω β ι : Type*} {m : MeasurableSpace Ω}
section Basic
variable [Preorder ι] [InfSet ι] {u : ι → Ω → β}
end Basic
section Inequalities
variable [ConditionallyCompleteLinearOrder ι] {u : ι → Ω → β} {s : Set β} {n i : ι} {ω : Ω}
end Inequalities
section CompleteLattice
variable [CompleteLattice ι] {u : ι → Ω → β} {s : Set β}

theorem lhs_hittingAfter_eq_sInf [∀ ω, Decidable (∃ j, u j ω ∈ s)] (ω : Ω) :
    hittingAfter u s ⊥ ω
      = if ∃ j, u j ω ∈ s then ((sInf {i : ι | u i ω ∈ s} : ι) : WithTop ι)
        else (⊤ : WithTop ι) := by
  simp [hittingAfter]

end CompleteLattice
end MeasureTheory
