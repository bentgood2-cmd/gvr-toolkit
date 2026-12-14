import Mathlib.LinearAlgebra.SpecialLinearGroup

variable {R V : Type*} [CommRing R] [AddCommGroup V] [Module R V]
namespace SpecialLinearGroup
section rankOne
end rankOne
section CoeLemmas
variable (A B : SpecialLinearGroup R V)
end CoeLemmas

theorem lhs_toGeneralLinearGroup_injective :
    Function.Injective ⇑(toGeneralLinearGroup (R := R) (V := V)) := by
  simp [toGeneralLinearGroup, toLinearEquiv_injective]

end SpecialLinearGroup
