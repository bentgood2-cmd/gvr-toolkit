import Init.Data.Int.OfNat

namespace Nat.ToInt

theorem lhs_lt_eq {a b : Nat} {a' b' : Int}
    (h₁ : NatCast.natCast a = a') (h₂ : NatCast.natCast b = b') : (a < b) = (a' < b') := by
  simp only [← h₁, ← h₂, Int.ofNat_lt]

end Nat.ToInt
