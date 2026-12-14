import Mathlib.AlgebraicGeometry.Birational.RationalMap

universe u
open CategoryTheory hiding Quotient
namespace AlgebraicGeometry
variable {X Y Z S : Scheme.{u}}
namespace Scheme
namespace PartialMap

theorem lhs_equiv_of_restrict_eq (f g : X.PartialMap Y) {W₁ W₂ : X.Opens} {hW₁ : Dense (W₁ : Set X)}
    {hW₂ : Dense (W₂ : Set X)} {hW₁' : W₁ ≤ f.domain} {hW₂' : W₂ ≤ g.domain}
    (H : f.restrict W₁ hW₁ hW₁' = g.restrict W₂ hW₂ hW₂') : f.equiv g := by
  have e : W₁ = W₂ := congr($(H).domain)
  subst e
  exact ⟨W₁, hW₁, hW₁', hW₂', congr($(H).hom)⟩

end PartialMap
end Scheme
end AlgebraicGeometry
