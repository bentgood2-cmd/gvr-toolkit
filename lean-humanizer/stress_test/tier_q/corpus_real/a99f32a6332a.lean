import Mathlib.RingTheory.Norm.Defs

universe u v w
variable {R S : Type*} [CommRing R] [Ring S]
variable [Algebra R S]
variable {K : Type*} [Field K]
variable {ι : Type w}
open Module
open LinearMap
open Matrix
open scoped Matrix
namespace Algebra
variable (R)
variable {R}

theorem lhs_norm_algebraMap_of_basis [Fintype ι] (b : Basis ι R S) (x : R) :
    norm R (algebraMap R S x) = x ^ Fintype.card ι := by
  have := Classical.decEq ι
  rw [norm_apply, ← det_toMatrix b, lmul_algebraMap]
  simp

end Algebra
