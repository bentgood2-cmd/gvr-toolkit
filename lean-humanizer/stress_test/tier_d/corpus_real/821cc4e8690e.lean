import Mathlib.Algebra.Order.Module.Defs

open OrderDual
variable (α β : Type*)
section Defs
variable [SMul α β] [Preorder α] [Preorder β]
section Left
variable [Zero α]
end Left
section Right
variable [Zero β]
end Right
section LeftRight
variable [Zero α] [Zero β]
end LeftRight
end Defs
variable {α β} {a a₁ a₂ : α} {b b₁ b₂ : β}
section Mul
variable [Zero α] [Mul α] [Preorder α]
end Mul
section SMul
variable [SMul α β]
section Preorder
variable [Preorder α] [Preorder β]
section Left
variable [Zero α]
end Left
section Right
variable [Zero β]
end Right
section LeftRight
variable [Zero α] [Zero β]
end LeftRight
end Preorder
section PartialOrder
variable [Semiring α] [PartialOrder α]
end PartialOrder
section LinearOrder
variable [Preorder α] [LinearOrder β]
section Left
variable [Zero α]
end Left
section Right
variable [Zero β]
end Right
end LinearOrder
section LinearOrder
variable [LinearOrder α] [Preorder β]
section Right
variable [Zero β]
end Right
end LinearOrder
section LinearOrder
variable [LinearOrder α] [LinearOrder β]
section Right
variable [Zero β]
end Right
end LinearOrder
end SMul
section SMulZeroClass
variable [Zero α] [Zero β] [SMulZeroClass α β]
section Preorder
variable [Preorder α] [Preorder β]
end Preorder
end SMulZeroClass
section SMulWithZero
variable [Zero α] [Zero β] [SMulWithZero α β]
section Preorder
variable [Preorder α] [Preorder β]

theorem lhs_smul_nonneg_p [SMulPosMono α β] (ha : 0 ≤ a) (hb : 0 ≤ b₁) : 0 ≤ a • b₁ := by
  simpa only [zero_smul] using smul_le_smul_of_nonneg_right ha hb

end Preorder
end SMulWithZero
