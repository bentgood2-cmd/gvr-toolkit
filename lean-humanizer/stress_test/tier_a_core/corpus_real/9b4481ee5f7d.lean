import Init.Data.Bool

namespace Bool

theorem lhs_beq_self_right : ∀(a b : Bool), ((a == b) == b) = a := by decide

end Bool
