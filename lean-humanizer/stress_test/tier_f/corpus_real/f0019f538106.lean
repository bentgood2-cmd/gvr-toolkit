import Mathlib.Order.BooleanAlgebra.Defs

universe u v
variable {α : Type u} {x y z : α}

theorem Bool.lhs_sup_eq_bor : (· ⊔ ·) = or := by dsimp

