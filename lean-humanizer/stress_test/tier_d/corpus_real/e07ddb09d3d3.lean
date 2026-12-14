import Mathlib.SetTheory.Cardinal.Arithmetic

open Function Set Cardinal Equiv Order Ordinal
universe u v w
namespace Cardinal
section mul
end mul
section add

theorem lhs_add_eq_right {a b : Cardinal} (hb : ℵ₀ ≤ b) (ha : a ≤ b) : a + b = b := by
  rw [add_comm, add_eq_left hb ha]

end add
end Cardinal
