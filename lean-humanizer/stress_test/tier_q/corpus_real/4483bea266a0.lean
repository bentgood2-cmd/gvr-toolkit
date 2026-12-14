import Mathlib.RingTheory.Nilpotent.Lemmas

universe u v
open Function Module Set
variable {R S : Type*} {x y : R}
section CommSemiring
variable [CommSemiring R]
end CommSemiring
namespace LinearMap
variable (R) {A : Type v} [CommSemiring R] [Semiring A] [Algebra R A]
variable {R}
variable {ι M : Type*} [Fintype ι] [DecidableEq ι] [AddCommMonoid M] [Module R M]
end LinearMap

theorem Matrix.lhs_isNilpotent_toLin_p_iff {ι : Type*} [DecidableEq ι] [Fintype ι] [CommSemiring R]
    (A : Matrix ι ι R) :
    IsNilpotent A.toLin' ↔ IsNilpotent A := by
  have : A.toLin'.toMatrix (Pi.basisFun R ι) (Pi.basisFun R ι) = A := LinearMap.toMatrix'_toLin' A
  conv_rhs => rw [← this]
  rw [LinearMap.isNilpotent_toMatrix_iff]

