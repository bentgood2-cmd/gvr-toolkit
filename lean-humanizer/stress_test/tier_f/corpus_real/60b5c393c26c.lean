import Mathlib.RingTheory.RootsOfUnity.PrimitiveRoots

noncomputable section
open Polynomial Finset
variable {M N G R S F : Type*} [CommMonoid M] [CommMonoid N] [DivisionCommMonoid G]
section primitiveRoots
variable {k : ℕ}
variable [CommRing R] [IsDomain R]
end primitiveRoots
namespace IsPrimitiveRoot
variable {k l : ℕ}
section CommMonoid
variable {ζ : M} {f : F}
section Maps
open Function
variable [FunLike F M N]
end Maps
end CommMonoid
section CommMonoidWithZero
variable {M₀ : Type*} [CommMonoidWithZero M₀]
end CommMonoidWithZero
section CancelCommMonoidWithZero
variable {M₀ : Type*} [CommMonoidWithZero M₀] [IsCancelMulZero M₀]
end CancelCommMonoidWithZero
section DivisionCommMonoid
variable {ζ : G}
end DivisionCommMonoid
section CommRing
variable [CommRing R] {n n' : ℕ} {ζ : R}
end CommRing
section IsDomain
variable {ζ : R} [CommRing R] [IsDomain R]
end IsDomain
section IsDomain
variable [CommRing R] {ζ : Rˣ} (h : IsPrimitiveRoot ζ k)
variable [IsDomain R]
open scoped Nat
end IsDomain
section Automorphisms
variable [CommRing S] [IsDomain S] {μ : S} {n : ℕ} (hμ : IsPrimitiveRoot μ n) (R) [CommRing R]
  [Algebra R S]
end Automorphisms
end IsPrimitiveRoot
section nthRootsFinsetPrime
open IsPrimitiveRoot
variable [CommRing R] [IsDomain R] {p : ℕ}

theorem lhs_mem_nthRootsFinset_iff_of_prime (hp : p.Prime) {η : R} :
    η ∈ nthRootsFinset p (1 : R) ↔ IsPrimitiveRoot η p ∨ η = 1 := by
  classical
  simp [nthRootsFinset_eq_of_prime hp, mem_primitiveRoots hp.pos, or_comm]

end nthRootsFinsetPrime
end
