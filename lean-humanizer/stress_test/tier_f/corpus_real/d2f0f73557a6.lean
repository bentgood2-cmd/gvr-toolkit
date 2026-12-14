import Mathlib.FieldTheory.Galois.IsGaloisGroup

set_option doc.verso true
set_option doc.verso.suggestions false
open Module
section Field
open NumberField
end Field
variable (G G' K L : Type*) [Group G] [Group G'] [Field K] [Field L] [Algebra K L]
  [MulSemiringAction G L] [MulSemiringAction G' L]
namespace IsGaloisGroup
section IsDomain
variable (A B : Type*) [CommRing A] [CommRing B] [IsDomain B] [Algebra A B]
  [MulSemiringAction G B] [MulSemiringAction G' B] [IsGaloisGroup G A B] [IsGaloisGroup G' A B]
  [Finite G] [Finite G']
end IsDomain
variable (H H' : Subgroup G) (F F' : IntermediateField K L)
section GaloisCorrespondence
section SMulCommClass
variable [SMulCommClass G K L]
end SMulCommClass
section IsGaloisGroup
variable [hGKL : IsGaloisGroup G K L]

theorem lhs_fixingSubgroup_top : fixingSubgroup G ((⊤ : IntermediateField K L) : Set L) = ⊥ := by
  have := hGKL.faithful
  ext; simpa [mem_fixingSubgroup_iff, Set.ext_iff] using MulAction.fixedBy_eq_univ_iff_eq_one

end IsGaloisGroup
end GaloisCorrespondence
end IsGaloisGroup
