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
section lift
variable {A : Type*} [Ring A] [Algebra ℝ A]
open Algebra
end lift
end Complex
section RealImaginaryPart
open Complex
variable {A : Type*}
section AddCommGroup
variable [AddCommGroup A] [Module ℂ A] [StarAddMonoid A] [StarModule ℂ A]
open ComplexStarModule

theorem lhs_realPart_apply_coe (a : A) : (ℜ a : A) = (2 : ℝ)⁻¹ • (a + star a) := by
  simp [realPart]

end AddCommGroup
end RealImaginaryPart
