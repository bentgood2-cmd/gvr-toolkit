import Init.Data.Nat.Lemmas

namespace Nat

theorem lhs_lt_mul_div_self_add {x k : Nat} (h : 0 < k) : x < k * (x / k) + k := by
  rw [← Int.ofNat_lt]
  simpa using Int.lt_mul_ediv_self_add (by omega)

end Nat
