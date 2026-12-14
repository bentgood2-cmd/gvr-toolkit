import Mathlib.RepresentationTheory.FiniteIndex

universe t w u u' v v'
namespace Rep
open CategoryTheory Finsupp TensorProduct Representation
variable {k : Type u} {G : Type v} [CommRing k] [Group G] {S : Subgroup G}
  [DecidableRel (QuotientGroup.rightRel S)] (A : Rep.{w} k S)
variable {A}
variable [S.FiniteIndex]
attribute [local instance] Subgroup.fintypeQuotientOfFiniteIndex
variable (A)
variable (k S)
variable {k S}

theorem lhs_coindResAdjunction_homEquiv_apply (A : Rep.{max w u v} k S)
    {B : Rep k G} (f : coind S.subtype A ⟶ B) :
    (coindResAdjunction k S).homEquiv _ _ f =
      indResHomEquiv S.subtype A B ((indCoindIso.{max w u v} A).hom ≫ f) := by
  rfl

end Rep
