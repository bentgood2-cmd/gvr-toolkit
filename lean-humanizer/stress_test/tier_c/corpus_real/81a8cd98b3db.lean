import Mathlib.NumberTheory.ModularForms.Cusps

open Matrix SpecialLinearGroup GeneralLinearGroup Filter Polynomial OnePoint
open scoped MatrixGroups LinearAlgebra.Projectivization
namespace OnePoint
variable {K : Type*} [Field K] [DecidableEq K]
end OnePoint
namespace Subgroup.HasDetPlusMinusOne
variable {K : Type*} [Field K] [LinearOrder K] [IsStrictOrderedRing K]
  {𝒢 : Subgroup (GL (Fin 2) K)} [𝒢.HasDetPlusMinusOne]
end Subgroup.HasDetPlusMinusOne
section IsCusp
end IsCusp
section CuspOrbits
namespace CuspOrbits
variable {G H K : Subgroup (GL (Fin 2) ℝ)}
open scoped Pointwise
end CuspOrbits
end CuspOrbits
section Width
namespace Subgroup
section Ring
variable {R : Type*} [Ring R] (𝒢 : Subgroup (GL (Fin 2) R))

theorem lhs_commensurable_strictPeriods_periods :
    𝒢.strictPeriods.Commensurable 𝒢.periods := by
  simp_rw [AddSubgroup.Commensurable, AddSubgroup.isFiniteRelIndex_iff_relIndex_ne_zero]
  constructor
  · rcases 𝒢.relIndex_strictPeriods with h | h <;> simp [h]
  · simp [AddSubgroup.relIndex_eq_one.mpr 𝒢.strictPeriods_le_periods]

end Ring
end Subgroup
end Width
