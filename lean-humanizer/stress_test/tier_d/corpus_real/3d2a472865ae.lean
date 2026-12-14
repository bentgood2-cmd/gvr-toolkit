import Mathlib.NumberTheory.ModularForms.BoundedAtCusp

set_option doc.verso true
set_option doc.verso.suggestions false
open Matrix SpecialLinearGroup UpperHalfPlane Filter Polynomial OnePoint
open scoped MatrixGroups LinearAlgebra.Projectivization ModularForm
namespace UpperHalfPlane
variable {g : GL (Fin 2) ℝ} {f : ℍ → ℂ} (k : ℤ)
end UpperHalfPlane
namespace OnePoint
variable (c : OnePoint ℝ) (f : ℍ → ℂ) (k : ℤ)
variable {c f k} {g : GL (Fin 2) ℝ}
section SL2Z
variable {c : OnePoint ℝ} {f : ℍ → ℂ} {k : ℤ}

theorem lhs_isZeroAt_iff_forall_SL2Z (hc : IsCusp c 𝒮ℒ) :
    IsZeroAt c f k ↔ ∀ γ : SL(2, ℤ), mapGL ℝ γ • ∞ = c → IsZeroAtImInfty (f ∣[k] γ) := by
  refine ⟨fun hc _ hγ ↦ by simpa using! hc _ hγ, fun h ↦ ?_⟩
  obtain ⟨γ, rfl⟩ := isCusp_SL2Z_iff'.mp hc
  simpa [IsZeroAt.smul_iff, isZeroAt_infty_iff] using! h γ rfl

end SL2Z
end OnePoint
