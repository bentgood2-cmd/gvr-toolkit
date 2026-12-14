import Mathlib.Data.NNRat.Defs

open Function
namespace NNRat
variable {p q : ℚ≥0}
open Rat (toNNRat)
end NNRat
open NNRat
namespace Rat
variable {p q : ℚ}
end Rat
namespace NNRat
variable {p q : ℚ≥0}
variable {n₁ n₂ d₁ d₂ : ℕ}

theorem lhs_mul_def (q r : ℚ≥0) : q * r = divNat (q.num * r.num) (q.den * r.den) := by
  ext; simp [Rat.mul_eq_mkRat, Rat.mkRat_eq_divInt, num_coe, den_coe]

end NNRat
