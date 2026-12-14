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
variable {𝒢}

theorem lhs_strictPeriods_eq_periods_of_neg_one_mem (h𝒢 : -1 ∈ 𝒢) :
    𝒢.strictPeriods = 𝒢.periods := by
  simp [Subgroup.periods, adjoinNegOne_eq_self_iff.mpr h𝒢]

end Ring
end Subgroup
end Width
