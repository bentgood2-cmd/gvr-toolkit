import Mathlib.LinearAlgebra.Complex.Module

namespace Complex
open scoped Complex.SMul
variable {R : Type*} {S : Type*}
attribute [local ext] Complex.ext
section
variable {A : Type*} [Semiring A] [Algebra ℝ A]
end
open Module
end Complex
namespace Complex
open scoped ComplexConjugate

theorem lhs_toMatrix_conjAe :
    conjAe.toLinearEquiv.toLinearMap.toMatrix basisOneI basisOneI = !![1, 0; 0, -1] := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [LinearMap.toMatrix_apply]

end Complex
