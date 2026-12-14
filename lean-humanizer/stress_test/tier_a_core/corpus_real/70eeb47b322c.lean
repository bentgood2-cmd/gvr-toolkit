import Init.Data.Int.DivMod.Bootstrap

open Nat (succ)
namespace Int

theorem lhs_add_emod_eq_add_emod_right {m n k : Int} (i : Int)
    (H : m % n = k % n) : (m + i) % n = (k + i) % n := by
  rw [← emod_add_emod, ← emod_add_emod k, H]

end Int
