import Mathlib.Analysis.Complex.UpperHalfPlane.FixedPoints

open Matrix
open scoped MatrixGroups ComplexConjugate
namespace UpperHalfPlane
section GLAction
variable {g : GL (Fin 2) ℝ} {z w : ℍ}

theorem lhs_gl_smul_eq_iff_num_eq :
    g • z = w ↔ num g z = σ g w * denom g z := by
  rw [← (σ g).injective.eq_iff]
  simp [UpperHalfPlane.ext_iff, coe_smul, div_eq_iff]

end GLAction
end UpperHalfPlane
