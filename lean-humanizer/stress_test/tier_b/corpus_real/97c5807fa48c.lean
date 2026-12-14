import Mathlib.Algebra.Homology.Embedding.TruncGE

open CategoryTheory Limits ZeroObject Category
variable {ι ι' : Type*} {c : ComplexShape ι} {c' : ComplexShape ι'}
  {C : Type*} [Category* C] [HasZeroMorphisms C]
namespace HomologicalComplex
variable (K L M : HomologicalComplex C c') (φ : K ⟶ L) (φ' : L ⟶ M)
  (e : c.Embedding c') [e.IsTruncGE]
  [∀ i', K.HasHomology i'] [∀ i', L.HasHomology i'] [∀ i', M.HasHomology i']
namespace truncGE'
end truncGE'
section
variable [HasZeroObject C]
end
section
variable {K L M}
variable [HasZeroObject C]
end
namespace restrictionToTruncGE'

theorem lhs_f_eq_iso_hom_iso_inv {i : ι} {i' : ι'} (hi' : e.f i = i') (hi : ¬ e.BoundaryGE i) :
    f K e i = (K.restrictionXIso e hi').hom ≫ (K.truncGE'XIso e hi' hi).inv := by
  dsimp [f]
  rw [dite_eq_right hi]
  subst hi'
  simp [restrictionXIso]

end restrictionToTruncGE'
end HomologicalComplex
