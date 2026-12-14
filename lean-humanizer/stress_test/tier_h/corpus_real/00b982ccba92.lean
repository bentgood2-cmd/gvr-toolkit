import Mathlib.Order.Filter.CardinalInter

open Set Filter Cardinal
universe u
variable {ι : Type u} {α β : Type u} {c : Cardinal.{u}}
variable {l : Filter α}
namespace Filter
variable [CardinalInterFilter l c]

theorem EventuallySubset.lhs_cardinal_bInter {S : Set ι} (hS : #S < c)
    {s t : ∀ i ∈ S, Set α} (h : ∀ i hi, s i hi ≤ᶠ[l] t i hi) :
    ⋂ i ∈ S, s i ‹_› ≤ᶠ[l] ⋂ i ∈ S, t i ‹_› := by
  simp only [biInter_eq_iInter]
  exact EventuallySubset.cardinal_iInter hS fun i => h i i.2

end Filter
