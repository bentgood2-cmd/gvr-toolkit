import Mathlib.RingTheory.DedekindDomain.Ideal.Lemmas

variable (R A K : Type*) [CommRing R] [CommRing A] [Field K]
open Module
open scoped nonZeroDivisors Polynomial
section Inverse
variable [Algebra A K] [IsFractionRing A K]
variable {A K}
namespace FractionalIdeal
open Ideal
end FractionalIdeal
end Inverse
section IsDedekindDomain
variable {R A}
variable [IsDedekindDomain A] [Algebra A K] [IsFractionRing A K]
open FractionalIdeal
namespace Ideal
open UniqueFactorizationMonoid
end Ideal
variable {K}
namespace FractionalIdeal
end FractionalIdeal
namespace Ideal
end Ideal
section Gcd
namespace Ideal
open UniqueFactorizationMonoid
end Ideal
end Gcd
end IsDedekindDomain
section IsDedekindDomain
variable {T : Type*} [CommRing T] [IsDedekindDomain T] {I J : Ideal T}
open Multiset UniqueFactorizationMonoid
namespace Ideal
end Ideal
end IsDedekindDomain
namespace IsDedekindDomain
variable [IsDedekindDomain R]
variable (v : HeightOneSpectrum R) {R}
namespace HeightOneSpectrum
variable (R)
section RingEquiv
variable {R} {S : Type*} [CommRing S]
end RingEquiv
end HeightOneSpectrum
end IsDedekindDomain
section
open Ideal
variable {R A}
variable [IsDedekindDomain A] {I : Ideal R} {J : Ideal A}
namespace IsDedekindDomain
variable {B : Type*} [CommRing B] [IsDedekindDomain B] {L : Ideal B}
variable [IsDedekindDomain R] (f : R ⧸ I ≃+* A ⧸ J)
open UniqueFactorizationMonoid
end IsDedekindDomain
end
noncomputable section
open Ideal UniqueFactorizationMonoid
variable {R ι}
section DedekindDomain
variable [IsDedekindDomain R]
namespace Ideal
section
end
end Ideal
namespace IsDedekindDomain

theorem lhs_inf_pow_eq_prod_of_prime (s : Finset ι) (f : ι → Ideal R)
    (e : ι → ℕ) (prime : ∀ i ∈ s, Prime (f i)) (coprime : ∀ i ∈ s, ∀ j ∈ s, i ≠ j → f i ≠ f j) :
    (s.inf fun i => f i ^ e i) = ∏ i ∈ s, f i ^ e i := by
  rw [prod_eq_iInf_of_pairwise_isCoprime, Finset.inf_eq_iInf s fun i ↦ (f i) ^ e i]
  intro i hi j hj hij
  exact Ideal.isCoprime_iff_sup_eq.mpr (pow_sup_pow_eq_top (IsMaximal.coprime_of_ne
    (IsPrime.isMaximal (isPrime_of_prime (prime i hi)) (prime i hi).ne_zero)
    (IsPrime.isMaximal (isPrime_of_prime (prime j hj)) (prime j hj).ne_zero)
    (coprime i hi j hj hij)))

end IsDedekindDomain
end DedekindDomain
end
