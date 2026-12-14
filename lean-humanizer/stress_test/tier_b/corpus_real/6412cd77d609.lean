import Mathlib.FieldTheory.RatFunc.Basic

universe u v
noncomputable section
open scoped nonZeroDivisors Polynomial
variable {K : Type u}
namespace RatFunc
section Field
variable [CommRing K]
section IsDomain
variable [IsDomain K]
end IsDomain
section SMul
variable {R : Type*}
section IsDomain
variable [IsDomain K]
variable [Monoid R] [DistribMulAction R K[X]]
variable [IsScalarTower R K[X] K[X]]
end IsDomain
end SMul
variable (K)
end Field
section CommRing
variable (K) [CommRing K]
variable {K}
section LiftHom
open RatFunc
variable {G₀ L R S F : Type*} [CommGroupWithZero G₀] [Field L] [CommRing R] [CommRing S]
variable [FunLike F R[X] S[X]]
end LiftHom
variable (K)
section IsFractionRing
section IsDomain
variable [IsDomain K]
variable {K}
variable (K)
variable {K}
section LiftAlgHom
variable {L R S : Type*} [Field L] [CommRing R] [IsDomain R] [CommSemiring S] [Algebra S K[X]]
  [Algebra S L] [Algebra S R[X]] (φ : K[X] →ₐ[S] L) (hφ : K[X]⁰ ≤ L⁰.comap φ)
end LiftAlgHom
variable (K)
variable {K}
section lift
variable (R L : Type*) [CommRing R] [Field L] [IsDomain R] [Algebra R[X] L] [FaithfulSMul R[X] L]
attribute [local instance] Polynomial.algebra
section rank
attribute [local instance] Polynomial.algebra
variable (k K : Type*) [Field k] [Field K] [Algebra k K] [Algebra.IsAlgebraic k K]
end rank
end lift
section IsScalarTower
end IsScalarTower
end IsDomain
end IsFractionRing
end CommRing
section NumDenom
open GCDMonoid Polynomial
variable [Field K]

theorem lhs_map_apply {R F : Type*} [CommRing R] [IsDomain R]
    [FunLike F K[X] R[X]] [MonoidHomClass F K[X] R[X]] (φ : F)
    (hφ : K[X]⁰ ≤ R[X]⁰.comap φ) (f : K⟮X⟯) :
    map φ hφ f = algebraMap _ _ (φ f.num) / algebraMap _ _ (φ f.denom) := by
  rw [← num_div_denom f, map_apply_div_ne_zero, num_div_denom f]
  exact denom_ne_zero _

end NumDenom
end RatFunc
end
