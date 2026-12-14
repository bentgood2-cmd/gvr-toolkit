import Init.Data.Int.OfNat

namespace Nat.ToInt
end Nat.ToInt
namespace Int.Nonneg

theorem lhs_toPoly (e : Int) : e ≥ 0 → -1 * e ≤ 0 := by omega

end Int.Nonneg
