import Mathlib.Data.Nat.Cast.SetInterval

set_option doc.verso true
set_option doc.verso.suggestions false
open Set
namespace Nat

theorem lhs_image_cast_int_Iic (a : ℕ) : (↑) '' Iic a = Icc (0 : ℤ) a := by
  rw [← Icc_bot, image_cast_int_Icc]; rfl

end Nat
