import Mathlib.Data.LawfulXor.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
variable {α : Type*} [XorOp α] [Zero α] [LawfulXor α]

theorem lhs_xor_xor_cancel_comm (a b : α) : a ^^^ b ^^^ a = b := by
  rw [xor_comm a, xor_cancel_right]

