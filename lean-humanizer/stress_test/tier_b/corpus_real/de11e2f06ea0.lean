import Mathlib.GroupTheory.SpecificGroups.Alternating.KleinFour

namespace alternatingGroup
open Equiv.Perm Equiv
variable {α : Type*} [DecidableEq α] [Fintype α]

theorem lhs_characteristic_kleinFour (hα4 : Nat.card α = 4) :
    (kleinFour α).Characteristic := by
  obtain ⟨S : Sylow 2 (alternatingGroup α)⟩ := Sylow.nonempty (G := alternatingGroup α)
  have _ := subsingleton_two_sylow hα4
  rw [← two_sylow_eq_kleinFour_of_card_eq_four hα4 S]
  exact Sylow.characteristic_of_subsingleton _

end alternatingGroup
