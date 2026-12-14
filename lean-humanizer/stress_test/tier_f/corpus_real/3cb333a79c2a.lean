import Mathlib.RingTheory.MvPolynomial.Homogeneous

namespace MvPolynomial
variable {σ : Type*} {τ : Type*} {R : Type*} {S : Type*}
open Finsupp
variable [CommSemiring R]

theorem lhs_weightedTotalDegree_singleton [DecidableEq σ] (p : MvPolynomial σ R) :
    weightedTotalDegree (fun i => {i}) p = degrees p := by
  rw [degrees_def]; rfl

end MvPolynomial
