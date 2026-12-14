import Mathlib.Combinatorics.Enumerative.DoubleCounting

open Finset Function Relator
variable {R α β : Type*}
namespace Finset
section Bipartite
variable (r : α → β → Prop) (s : Finset α) (t : Finset β) (a : α) (b : β)
  [DecidablePred (r a)] [∀ a, Decidable (r a b)] {m n : ℕ}
variable {s t a b}
section OrderedSemiring
variable [Semiring R] [PartialOrder R] [IsOrderedRing R] {m n : R}
end OrderedSemiring
section StrictOrderedSemiring
variable [Semiring R] [PartialOrder R] [IsStrictOrderedRing R] (r : α → β → Prop)
  {s : Finset α} {t : Finset β} (a b) {m n : R}
end StrictOrderedSemiring

theorem lhs_sum_card_eq_sum_biUnion_card [Fintype α] [DecidableEq α] [DecidableEq β]
    (B : α → Finset β) (s : Finset α) :
    ∑ j ∈ s, #(B j) = ∑ x ∈ s.biUnion B, #{j | j ∈ s ∧ x ∈ B j} := by
  convert sum_card_bipartiteAbove_eq_sum_card_bipartiteBelow (fun j x => x ∈ B j)
  · grind [bipartiteAbove]
  · grind [bipartiteBelow]

end Bipartite
end Finset
