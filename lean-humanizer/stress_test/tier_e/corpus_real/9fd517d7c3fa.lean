import Mathlib.RingTheory.Polynomial.Cyclotomic.Basic

open scoped Polynomial
noncomputable section
universe u
namespace Polynomial
section Cyclotomic'
section IsDomain
variable {R : Type*} [CommRing R] [IsDomain R]
end IsDomain
section Field
variable {K : Type*} [Field K]
end Field
end Cyclotomic'
section Cyclotomic
open Finset
section ArithmeticFunction
open ArithmeticFunction
open scoped ArithmeticFunction.Moebius
end ArithmeticFunction
end Cyclotomic
section Order
end Order
section miscellaneous
open Finset
variable {R : Type*} [CommRing R] {ζ : R} {n : ℕ} (x y : R)

theorem lhs_dvd_C_mul_X_sub_one_pow_add_one {p : ℕ} (hpri : p.Prime)
    (hp : p ≠ 2) (a r : R) (h₁ : r ∣ a ^ p) (h₂ : r ∣ p * a) : C r ∣ (C a * X - 1) ^ p + 1 := by
  have := hpri.dvd_add_pow_sub_pow_of_dvd (C a * X) (-1) (r := C r) ?_ ?_
  · rwa [← sub_eq_add_neg, (hpri.odd_of_ne_two hp).neg_pow, one_pow, sub_neg_eq_add] at this
  · simp only [mul_pow, ← map_pow, dvd_mul_right, (_root_.map_dvd C h₁).trans]
  simp only [map_mul, map_natCast, ← mul_assoc, dvd_mul_right, (_root_.map_dvd C h₂).trans]

end miscellaneous
end Polynomial
end
