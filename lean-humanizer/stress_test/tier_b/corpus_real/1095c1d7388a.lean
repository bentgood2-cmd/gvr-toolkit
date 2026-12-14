import Mathlib.SetTheory.Ordinal.Principal

universe u
open Order
namespace Ordinal
variable {a b c o : Ordinal.{u}}
section Arbitrary
variable {op : Ordinal → Ordinal → Ordinal}
end Arbitrary

theorem IsPrincipal.lhs_add_eq_right_of_le (hb : IsPrincipal (· + ·) b)
    (hab : a < b) (hbc : b ≤ c) : a + c = c := by
  rw [← Ordinal.add_sub_cancel_of_le hbc, ← add_assoc, hb.add_eq_right hab,
    Ordinal.add_sub_cancel_of_le hbc]

end Ordinal
