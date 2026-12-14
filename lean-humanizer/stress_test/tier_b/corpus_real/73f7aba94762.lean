import Mathlib.Order.Interval.Finset.Basic

open Function OrderDual
open scoped FinsetInterval
variable {ι α : Type*} {a a₁ a₂ b b₁ b₂ c x : α}
namespace Finset
section Preorder
variable [Preorder α]
section LocallyFiniteOrder
variable [LocallyFiniteOrder α]
variable (a)
variable {a}
section Filter
variable (a b) [Fintype α]
end Filter
end LocallyFiniteOrder
section LocallyFiniteOrderTop
variable [LocallyFiniteOrderTop α]
variable [LocallyFiniteOrder α]
end LocallyFiniteOrderTop
section LocallyFiniteOrderBot
variable [LocallyFiniteOrderBot α]
variable [LocallyFiniteOrder α]
end LocallyFiniteOrderBot
section LocallyFiniteOrderTop
variable [LocallyFiniteOrderTop α] {a : α}
variable [Fintype α]
end LocallyFiniteOrderTop
section LocallyFiniteOrderBot
variable [LocallyFiniteOrderBot α] {a : α}
variable [Fintype α]
end LocallyFiniteOrderBot
section LocallyFiniteOrder
variable [LocallyFiniteOrder α]
end LocallyFiniteOrder
variable [LocallyFiniteOrderTop α] [LocallyFiniteOrderBot α]
end Preorder
section PartialOrder
variable [PartialOrder α] [LocallyFiniteOrder α] {a b c : α}
section DecidableEq
variable [DecidableEq α]
end DecidableEq
end PartialOrder
section Prod
variable {β : Type*}
section sectL
variable [Preorder α] [PartialOrder β] [LocallyFiniteOrder α] [LocallyFiniteOrder β]
  [DecidableLE (α × β)] (a b : α) (c : β)
end sectL
section sectR
variable [PartialOrder α] [Preorder β] [LocallyFiniteOrder α] [LocallyFiniteOrder β]
  [DecidableLE (α × β)] (c : α) (a b : β)
end sectR
end Prod
section BoundedPartialOrder
variable [PartialOrder α]
section OrderTop
variable [LocallyFiniteOrderTop α]
end OrderTop
section OrderBot
variable [LocallyFiniteOrderBot α]

theorem lhs_Iic_bot [OrderBot α] : Iic (⊥ : α) = {⊥} := by ext; simp

end OrderBot
end BoundedPartialOrder
end Finset
