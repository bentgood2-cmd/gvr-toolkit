import Mathlib.FieldTheory.Finite.GaloisField

noncomputable section
open Polynomial Finset
open scoped Polynomial
variable (p : ℕ) [Fact p.Prime] (n : ℕ)
namespace GaloisField
variable (p : ℕ) [h_prime : Fact p.Prime] (n : ℕ)
section Fintype
variable {K : Type*} [Field K] [Fintype K] [Algebra (ZMod p) K]
end Fintype
section Finite
variable {K : Type*} [Field K] [Algebra (ZMod p) K]

theorem _root_.FiniteField.lhs_isSplittingField_of_nat_card_eq (h : Nat.card K = p ^ n) :
    IsSplittingField (ZMod p) K (X ^ p ^ n - X) := by
  have : Finite K := (Nat.card_pos_iff.mp (h ▸ pow_pos h_prime.1.pos n)).2
  have : Fintype K := Fintype.ofFinite K
  rw [← h, Nat.card_eq_fintype_card]
  exact FiniteField.isSplittingField_sub K (ZMod p)

end Finite
end GaloisField
end
