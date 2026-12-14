import Mathlib.Algebra.Homology.HomotopyCategory.HomComplexCohomology

set_option doc.verso true
set_option doc.verso.suggestions false
open CategoryTheory Category Limits Preadditive
universe v u
variable {C : Type u} [Category.{v} C] [Preadditive C]
namespace CochainComplex
variable (R : Type*) [Ring R] (K L : CochainComplex C ℤ) (n m p : ℤ)
namespace HomComplex
namespace CohomologyClass
variable {K L n}

theorem lhs_rec {motive : CohomologyClass K L n → Prop}
    (mk : ∀ (x : Cocycle K L n), motive (mk x))
    (x : CohomologyClass K L n) :
    motive x := by
  obtain ⟨x, rfl⟩ := x.mk_surjective
  exact mk x

end CohomologyClass
end HomComplex
end CochainComplex
