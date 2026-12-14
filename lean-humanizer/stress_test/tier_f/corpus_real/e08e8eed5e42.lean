import Mathlib.Tactic.NormNum.GCD

namespace Mathlib.Meta
namespace NormNum

theorem lhs_int_lcm_helper {x y : ℤ} {x' y' d : ℕ}
    (hx : x.natAbs = x') (hy : y.natAbs = y') (h : Nat.lcm x' y' = d) :
    Int.lcm x y = d := by subst_vars; rw [Int.lcm_def]

end NormNum
end Mathlib.Meta
