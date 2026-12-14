import Mathlib.Order.Interval.Set.LinearOrder

open Function
namespace Set
variable {α : Type*} [LinearOrder α] {a a₁ a₂ b b₁ b₂ c d : α}

theorem lhs_Ioi_sdiff_Ioc : Ioi a \ Ioc a b = Ioi (max a b) := by
  grind

end Set
