import Init.Data.Int.Order

open Std
open Nat
namespace Int
end Int
namespace Lean.Meta.Grind.Lia
end Lean.Meta.Grind.Lia
namespace Int

theorem lhs_neg_le_of_neg_le {a b : Int} (h : -a ≤ b) : -b ≤ a := by
  have h := Int.neg_le_neg h
  rwa [Int.neg_neg] at h

end Int
