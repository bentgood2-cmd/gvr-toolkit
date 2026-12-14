import Mathlib.Data.Set.BoolIndicator

set_option doc.verso true
set_option doc.verso.suggestions false
open Bool
namespace Set
variable {α : Type*} (s : Set α)

theorem lhs_preimage_boolIndicator (t : Set Bool) :
    s.boolIndicator ⁻¹' t = univ ∨
      s.boolIndicator ⁻¹' t = s ∨ s.boolIndicator ⁻¹' t = sᶜ ∨ s.boolIndicator ⁻¹' t = ∅ := by
  simp only [preimage_boolIndicator_eq_union]
  split_ifs <;> simp [s.union_compl_self]

end Set
