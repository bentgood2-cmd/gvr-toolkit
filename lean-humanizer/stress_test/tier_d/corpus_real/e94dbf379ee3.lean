import Mathlib.LinearAlgebra.Matrix.SpecialLinearGroup

namespace Matrix
universe u v
open LinearMap
section
variable (n : Type u) [DecidableEq n] [Fintype n] (R : Type v) [CommRing R]
end
namespace SpecialLinearGroup
variable {n : Type u} [DecidableEq n] [Fintype n] {R : Type v} [CommRing R]
local notation:1024 "↑ₘ" A:1024 => ((A : SpecialLinearGroup n R) : Matrix n n R)
section CoeFnInstance
end CoeFnInstance
section CoeLemmas
variable (A B : SpecialLinearGroup n R)
end CoeLemmas
variable {S T : Type*} [CommRing S] [CommRing T]
section Equiv
variable (n) (e : R ≃+* S) (g : S ≃+* T)
end Equiv
section Reindex
variable (R) {m o : Type*} [DecidableEq m] [Fintype m] [DecidableEq o] [Fintype o]
end Reindex
section Prod
variable (n R S)
end Prod
section Pi
variable (n) {ι : Type*} (R : ι → Type*) [Π i, CommRing (R i)]
end Pi
section center
open Subgroup
end center
section cast
end cast
section Neg
variable [Fact (Even (Fintype.card n))]
end Neg
section SpecialCases
open scoped MatrixGroups
end SpecialCases
end SpecialLinearGroup
end Matrix
namespace IsCoprime
open Matrix SpecialLinearGroup
open scoped MatrixGroups
variable {R : Type*} [CommRing R]
end IsCoprime
namespace Matrix
section Action
variable {F : Type*} [CommRing F] {ι : Type*} [DecidableEq ι] [Fintype ι]
end Action
section transvection
variable {ι F : Type*} [DecidableEq ι] [Fintype ι] [CommRing F]
namespace SpecialLinearGroup
end SpecialLinearGroup
namespace TransvectionStruct
end TransvectionStruct
end transvection
section SL2
variable {F : Type*} [Field F]
open scoped MatrixGroups
namespace SpecialLinearGroup
section induction
variable {ι R : Type*} [Fintype ι] [DecidableEq ι] [CommRing R]
end induction
end SpecialLinearGroup
open Matrix.SpecialLinearGroup
open scoped commutatorElement

theorem lhs_diag2_decompose (a : F) (ha : a ≠ 0) :
    diag2 a ha = SpecialLinearGroup.transvection zero_ne_one a *
      SpecialLinearGroup.transvection one_ne_zero (- a⁻¹) *
      SpecialLinearGroup.transvection zero_ne_one a *
      SpecialLinearGroup.transvection zero_ne_one (-1) *
      SpecialLinearGroup.transvection one_ne_zero 1 *
      SpecialLinearGroup.transvection zero_ne_one (-1) := by
  ext i j
  fin_cases i <;> fin_cases j <;>
  simp [diag2_coe', transvection_coe, mul_add, add_mul, mul_inv_cancel₀ ha, inv_mul_cancel₀ ha]

end SL2
end Matrix
