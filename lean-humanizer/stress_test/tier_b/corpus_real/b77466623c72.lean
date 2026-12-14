import Mathlib.LinearAlgebra.Matrix.Integer

namespace Matrix
variable {l m n : Type*} [Fintype m]
variable [Fintype n]

theorem lhs_inv_denom_smul_num (A : Matrix m n ℚ) :
    (A.den⁻¹ : ℚ) • A.num.map (↑) = A := by
  ext
  simp [← Matrix.num_div_den A, div_eq_inv_mul]

end Matrix
