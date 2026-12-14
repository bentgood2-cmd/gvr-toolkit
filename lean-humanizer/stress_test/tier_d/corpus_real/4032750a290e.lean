import Mathlib.RingTheory.Valuation.ValuationSubring

universe u
noncomputable section
variable (K : Type u) [Field K]
namespace ValuationSubring
variable {K}
variable (A : ValuationSubring K)
section Order
section
variable [Ring.KrullDimLE 1 A] {B : ValuationSubring K}
end
end Order
end ValuationSubring
namespace Valuation
variable {K}
variable {Γ Γ₁ Γ₂ : Type*} [LinearOrderedCommGroupWithZero Γ]
  [LinearOrderedCommGroupWithZero Γ₁] [LinearOrderedCommGroupWithZero Γ₂] (v : Valuation K Γ)
  (v₁ : Valuation K Γ₁) (v₂ : Valuation K Γ₂)
end Valuation
namespace ValuationSubring
variable {K}
variable (A : ValuationSubring K)
section UnitGroup
end UnitGroup
section nonunits
variable {A}
end nonunits
section PrincipalUnitGroup

theorem lhs_ker_unitGroupToResidueFieldUnits :
    A.unitGroupToResidueFieldUnits.ker = A.principalUnitGroup.comap A.unitGroup.subtype := by
  ext
  simp_rw [Subgroup.mem_comap, Subgroup.coe_subtype, coe_mem_principalUnitGroup_iff,
    unitGroupToResidueFieldUnits, IsLocalRing.residue, RingHom.toMonoidHom_eq_coe,
    MulEquiv.toMonoidHom_eq_coe, MonoidHom.mem_ker, MonoidHom.coe_comp, MonoidHom.coe_ofClass,
    Function.comp_apply]

end PrincipalUnitGroup
end ValuationSubring
end
