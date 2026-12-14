import Mathlib.AlgebraicGeometry.Morphisms.Proper

noncomputable section
open CategoryTheory
universe u
namespace AlgebraicGeometry
variable {X Y Z S : Scheme.{u}} (f : X ⟶ Y) (g : Y ⟶ Z)
namespace IsProper
end IsProper
section GlobalSection
variable (K : Type u) [Field K]

theorem lhs_isField_of_universallyClosed (f : X ⟶ Spec ↧K)
    [IsIntegral X] [UniversallyClosed f] : IsField Γ(X, ⊤) := by
  let F := (Scheme.ΓSpecIso _).inv ≫ f.appTop
  have : F.hom.IsIntegral := by
    apply RingHom.isIntegral_respectsIso.2 (e := (Scheme.ΓSpecIso _).symm.commRingCatIsoToRingEquiv)
    exact isIntegral_appTop_of_universallyClosed f
  algebraize [F.hom]
  exact isField_of_isIntegral_of_isField' (Field.toIsField K)

end GlobalSection
end AlgebraicGeometry
end
