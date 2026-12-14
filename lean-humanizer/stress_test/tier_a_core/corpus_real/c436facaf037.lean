import Init.Data.Int.DivMod.Bootstrap

open Nat (succ)
namespace Int

theorem lhs_add_emod_emod (m n k : Int) : (m + n % k) % k = (m + n) % k := by
  rw [Int.add_comm, emod_add_emod, Int.add_comm]

end Int
