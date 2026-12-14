import Mathlib.RingTheory.ClassGroup.ExtendedHom

open scoped nonZeroDivisors
namespace ClassGroup
section Map
variable {A B C : Type*} [CommRing A] [IsDomain A] [CommRing B] [IsDomain B] [CommRing C]
  [IsDomain C]

theorem lhs_map_map (f : A →+* B) (hf : Function.Injective f) (g : B →+* C)
    (hg : Function.Injective g) (x : ClassGroup A) :
    map g hg (map f hf x) = map (g.comp f) (hg.comp hf) x := by
  induction x using QuotientGroup.induction_on with | H α
  simp only [map_quotientMk]
  congr 1
  ext : 1
  exact FractionalIdeal.extended_extended _ _ _ _

end Map
end ClassGroup
