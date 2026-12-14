import Mathlib.RingTheory.Ideal.Over

set_option doc.verso true
set_option doc.verso.suggestions false
variable {R : Type*} [CommRing R]
namespace Ideal
open Submodule
open scoped Pointwise
section CommRing
variable {S : Type*} [CommRing S] {f : R →+* S}
variable {p : Ideal R} {P : Ideal S}

theorem lhs_comap_eq_of_scalar_tower_quotient [Algebra R S] [Algebra (R ⧸ p) (S ⧸ P)]
    [IsScalarTower R (R ⧸ p) (S ⧸ P)] (h : Function.Injective (algebraMap (R ⧸ p) (S ⧸ P))) :
    comap (algebraMap R S) P = p := by
  ext x
  rw [mem_comap, ← Quotient.eq_zero_iff_mem, ← Quotient.eq_zero_iff_mem, Quotient.mk_algebraMap,
    IsScalarTower.algebraMap_apply R (R ⧸ p) (S ⧸ P), Quotient.algebraMap_eq]
  exact map_eq_zero_iff _ h

end CommRing
end Ideal
