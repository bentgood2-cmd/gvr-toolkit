import Mathlib.Data.NNRat.Lemmas

open scoped NNRat
namespace NNRat
variable {α : Type*}
end NNRat
open NNRat
namespace Rat
variable {p q : ℚ}
end Rat
namespace NNRat
variable {q : ℚ≥0}

theorem lhs_mul_den (q₁ q₂ : ℚ≥0) :
    (q₁ * q₂).den = q₁.den * q₂.den / Nat.gcd (q₁.num * q₂.num) (q₁.den * q₂.den) := by
  convert! Rat.mul_den q₁ q₂
  norm_cast

end NNRat
