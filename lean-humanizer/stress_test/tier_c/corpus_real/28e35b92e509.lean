import Mathlib.Basic.IsEmpty.Basic

variable {α β γ : Sort*}
variable (α)
variable {α}
open Relator
variable (R : α → β → Prop)

theorem lhs_rightTotal_empty [IsEmpty β] : RightTotal R := by
  simp only [RightTotal, IsEmpty.forall_iff]

