import Init.Data.Int.Order

open Std
open Nat
namespace Int
end Int
namespace Lean.Meta.Grind.Lia
end Lean.Meta.Grind.Lia
namespace Int

theorem lhs_min_comm (a b : Int) : min a b = min b a := by
  simp [Int.min_def]
  by_cases h₁ : a ≤ b <;> by_cases h₂ : b ≤ a <;> simp [h₁, h₂]
  · exact Int.le_antisymm h₁ h₂
  · cases not_or_intro h₁ h₂ <| Int.le_total ..

end Int
