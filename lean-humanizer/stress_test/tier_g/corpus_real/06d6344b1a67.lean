import Mathlib.RingTheory.DividedPowers.Basic

open Finset Nat Ideal
section DividedPowersDefinition
variable {A : Type*} [CommSemiring A] (I : Ideal A)
end DividedPowersDefinition
namespace DividedPowers
section BasicLemmas
variable {A : Type*} [CommSemiring A] {I : Ideal A} {a b : A}
variable (hI : DividedPowers I)

theorem lhs_dpow_smul {n : ℕ} (ha : a ∈ I) :
    hI.dpow n (b • a) = b ^ n • hI.dpow n a := by
  simp only [smul_eq_mul, hI.dpow_mul, ha]

end BasicLemmas
end DividedPowers
