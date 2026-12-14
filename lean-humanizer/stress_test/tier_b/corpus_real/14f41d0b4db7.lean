import Mathlib.Data.Int.Bitwise

namespace Int

theorem lhs_land_bit (a m b n) : land (bit a m) (bit b n) = bit (a && b) (land m n) := by
  rw [← bitwise_and, bitwise_bit]

end Int
