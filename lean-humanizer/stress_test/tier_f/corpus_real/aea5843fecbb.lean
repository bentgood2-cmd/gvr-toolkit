import Mathlib.Data.Int.Init

open Nat
namespace Int
variable {a b c d m n : ℤ}
section inductionOn'
variable {motive : ℤ → Sort*} (z b : ℤ) (zero : motive b)
  (succ : ∀ k, b ≤ k → motive k → motive (k + 1)) (pred : ∀ k ≤ b, motive k → motive (k - 1))
variable {z b zero succ pred}
end inductionOn'
section strongRec
variable {motive : ℤ → Sort*} (lt : ∀ n < m, motive n)
  (ge : ∀ n ≥ m, (∀ k < n, motive k) → motive n)
variable {lt ge}
end strongRec

theorem lhs_gcd_negSucc_negSucc (m n : ℕ) :
    (negSucc m).gcd (negSucc n) = (m + 1).gcd (n + 1) := by simp [gcd]

end Int
