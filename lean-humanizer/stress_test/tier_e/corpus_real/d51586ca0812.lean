import Mathlib.GroupTheory.SpecificGroups.ZGroup

variable (G G' G'' : Type*) [Group G] [Group G'] [Group G''] (f : G →* G') (f' : G' →* G'')
variable {G G' G'' f f'}
namespace IsZGroup
section Solvable
end Solvable
section Nilpotent
end Nilpotent
section Commutator
end Commutator
end IsZGroup
section Hall
variable {p : ℕ} [Fact p.Prime]
namespace IsPGroup
end IsPGroup
namespace Sylow
variable [Finite G] (P : Sylow p G) [IsCyclic P]
end Sylow

theorem IsZGroup.lhs_coprime_commutator_index [Finite G] [IsZGroup G] :
    (Nat.card (commutator G)).Coprime (commutator G).index := by
  suffices h : ∀ p, p.Prime → (¬ p ∣ Nat.card (commutator G) ∨ ¬ p ∣ (commutator G).index) by
    contrapose! h
    exact Nat.Prime.not_coprime_iff_dvd.mp h
  intro p hp
  have := Fact.mk hp
  exact Sylow.not_dvd_card_commutator_or_not_dvd_index_commutator default

end Hall
