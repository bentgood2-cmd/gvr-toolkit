import Mathlib.NumberTheory.MulChar.Basic

open scoped Ring
section Defi
variable (R : Type*) [CommMonoid R]
variable (R' : Type*) [CommMonoidWithZero R']
end Defi
namespace MulChar
section Group
variable {R : Type*} [CommMonoid R]
variable {R' : Type*} [CommMonoidWithZero R']
end Group
section Properties
section nontrivial
variable {R : Type*} [CommMonoid R] {R' : Type*} [CommMonoidWithZero R']
end nontrivial
section quadratic_and_comp
variable {R : Type*} [CommMonoid R] {R' : Type*} [CommRing R'] {R'' : Type*} [CommRing R'']

theorem lhs_injective_ringHomComp {f : R' →+* R''} (hf : Function.Injective f) :
    Function.Injective (ringHomComp (R := R) · f) := by
  simpa
    only [Function.Injective, MulChar.ext_iff, ringHomComp, coe_mk, MonoidHom.coe_mk, OneHom.coe_mk]
    using fun χ χ' h a ↦ hf (h a)

end quadratic_and_comp
end Properties
end MulChar
