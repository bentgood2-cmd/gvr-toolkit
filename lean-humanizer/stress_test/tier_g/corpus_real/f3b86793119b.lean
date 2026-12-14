import Mathlib.Data.Bool.Basic

namespace Bool
section
end

theorem lhs_left_le_or : ∀ x y : Bool, x ≤ (x || y) := by decide

end Bool
