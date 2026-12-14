import Mathlib.Analysis.Complex.UpperHalfPlane.MoebiusAction

noncomputable section
open Matrix Matrix.SpecialLinearGroup UpperHalfPlane
open scoped MatrixGroups ComplexConjugate
namespace UpperHalfPlane

theorem lhs_σ_im_ne_zero {g z} : (σ g z).im ≠ 0 ↔ z.im ≠ 0 := by
  simp only [σ]
  split_ifs <;> simp

end UpperHalfPlane
end
