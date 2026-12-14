import Mathlib.Analysis.SpecialFunctions.Pow.NthRootLemmas

namespace Nat
variable {n a b guess fuel : ℕ}

theorem lhs_nthRoot_eq_of_le_of_lt (h₁ : a ^ n ≤ b) (h₂ : b < (a + 1) ^ n) :
    nthRoot n b = a := by
  rcases eq_or_ne n 0 with rfl | hn
  · grind
  simp only [← le_nthRoot_iff hn, ← nthRoot_lt_iff hn] at h₁ h₂
  grind

end Nat
