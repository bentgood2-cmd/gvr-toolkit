import Mathlib.SetTheory.Cardinal.Cofinality.Club

universe u v
open Cardinal Order Set
variable {α : Type v} {s t : Set α} {x : α} [LinearOrder α]
namespace IsClub
section WellFoundedLT
variable [WellFoundedLT α]
attribute [local instance]
  WellFoundedLT.toOrderBot WellFoundedLT.conditionallyCompleteLinearOrderBot
end WellFoundedLT
end IsClub
section WellFoundedLT
variable [WellFoundedLT α]

theorem lhs_isStationary_union_iff (hα : cof α ≠ ℵ₀) :
    IsStationary (s ∪ t) ↔ IsStationary s ∨ IsStationary t := by
  simpa using isStationary_sUnion_iff_of_countable (s := {s, t}) hα

end WellFoundedLT
