import Init.Data.Int.OfNat

namespace Nat.ToInt

theorem lhs_mod_congr {a b : Nat} {a' b' : Int}
    (h₁ : NatCast.natCast a = a') (h₂ : NatCast.natCast b = b') : NatCast.natCast (a % b) = a' % b' := by
  simp_all [Int.natCast_emod]

end Nat.ToInt
