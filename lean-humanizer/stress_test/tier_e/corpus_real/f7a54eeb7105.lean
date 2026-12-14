import Mathlib.RingTheory.RingHom.EssFiniteType

set_option doc.verso true
set_option doc.verso.suggestions false
namespace RingHom.EssFiniteType
variable {R S T : Type*} [CommRing R] [CommRing S] [CommRing T]

theorem lhs_residueFieldMap {f : R →+* S} [IsLocalRing R] [IsLocalRing S] [IsLocalHom f]
    (hf : f.EssFiniteType) :
    (IsLocalRing.ResidueField.map f).EssFiniteType := by
  refine .of_comp (IsLocalRing.residue R) ?_
  rw [IsLocalRing.ResidueField.map_comp_residue]
  exact .comp hf (FiniteType.of_surjective _ IsLocalRing.residue_surjective).essFiniteType

end RingHom.EssFiniteType
