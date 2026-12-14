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
variable [TopologicalSpace R] [IsTopologicalRing R]
end Ring
section Real
variable (𝒢 : Subgroup (GL (Fin 2) ℝ))
open scoped Pointwise
end Real
end Subgroup
open Subgroup
namespace CongruenceSubgroup

theorem lhs_strictPeriods_Gamma (N : ℕ) :
    strictPeriods (Gamma N : Subgroup (GL (Fin 2) ℝ)) = AddSubgroup.zmultiples ↑N := by
  ext x
  have : AddSubgroup.zmultiples ↑N = .map (Int.castAddHom ℝ) (.zmultiples N) := by simp
  simp only [this, mem_strictPeriods_iff, Subgroup.mem_map, Gamma_mem]
  constructor
  · rintro ⟨g, ⟨-, hg, -, -⟩, hx⟩
    rw [show x = g 0 1 by simpa using congr($hx.symm 0 1)]
    apply AddSubgroup.mem_map_of_mem
    rwa [Int.mem_zmultiples_iff, ← ZMod.intCast_zmod_eq_zero_iff_dvd]
  · simp only [AddSubgroup.mem_map, AddSubgroup.mem_zmultiples_iff, existsAndEq, true_and,
      Units.ext_iff, mapGL_coe_matrix, map_apply_coe, forall_exists_index]
    refine fun a ha ↦ ⟨ModularGroup.T ^ (a * N), by simp [ModularGroup.coe_T_zpow], ?_⟩
    ext i j
    fin_cases i <;> fin_cases j <;> simp [ModularGroup.coe_T_zpow, ← ha]

end CongruenceSubgroup
end Width
