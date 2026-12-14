import Mathlib.SetTheory.Cardinal.Ordinal

universe u v
open Cardinal Ordinal Set
namespace Cardinal
end Cardinal
namespace Ordinal

theorem lhs_isPrincipal_mul_ord {c : Cardinal} (hc : ℵ₀ ≤ c) : IsPrincipal (· * ·) c.ord := by
  intro a b ha hb
  rw [lt_ord, card_mul] at *
  exact mul_lt_of_lt hc ha hb

end Ordinal
