import Init.Data.Int.Order

open Std
open Nat
namespace Int
end Int
namespace Lean.Meta.Grind.Lia
end Lean.Meta.Grind.Lia
namespace Int

theorem lhs_toNat_of_nonneg {a : Int} (h : 0 ≤ a) : (toNat a : Int) = a := by
  rw [toNat_eq_max, Int.max_eq_left h]

end Int
