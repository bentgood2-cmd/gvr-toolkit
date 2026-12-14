import Mathlib.GroupTheory.Focal

open scoped commutatorElement
open Function Sylow
namespace Subgroup
section Definitions
variable {G : Type*} [Group G] (H : Subgroup G)
open scoped IsMulCommutative
end Definitions
section FocalSubgroupTheorem
variable {G : Type*} [Group G] {p : ℕ} [Fact p.Prime] (P : Sylow p G) [P.FiniteIndex]

theorem lhs_ker_restrict_transferFocal_eq_focalSubgroupOf :
    (P.transferFocal.domRestrict P).ker = P.focalSubgroupOf := by
  ext g
  have hQ : IsPGroup p (P ⧸ P.focalSubgroupOf) := P.isPGroup.to_quotient P.focalSubgroupOf
  rw [MonoidHom.mem_ker, MonoidHom.domRestrict_apply, transferFocal_eq_pow]
  simpa using (hQ.powEquiv' P.not_dvd_index).apply_eq_iff_eq (x := g) (y := 1)

end FocalSubgroupTheorem
end Subgroup
