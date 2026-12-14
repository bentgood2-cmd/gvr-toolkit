import Mathlib.Order.Basic

open Function
variable {ι α β : Type*} {π : ι → Type*}
section LE
variable [LE α] {a b c : α}
end LE
section LT
variable [LT α] {a b c : α}
end LT
section Preorder
variable [Preorder α] {a b c d : α}
namespace Mathlib.Tactic.GCongr
open Lean Meta
end Mathlib.Tactic.GCongr
end Preorder
section PartialOrder
variable [PartialOrder α] {a b : α}
namespace LE.le
end LE.le
end PartialOrder
section LinearOrder
variable [LinearOrder α] {a b : α}
namespace LE.le
end LE.le
namespace LT.lt
end LT.lt
section MinMaxRec
variable {p : α → Prop}
end MinMaxRec
end LinearOrder
namespace Sum
variable {α₁ α₂ : Type*} [LE β]
end Sum
section Pi
local infixl:50 " ≺ " => StrongLT
variable [∀ i, Preorder (π i)] {a b c : ∀ i, π i}
end Pi
section Function
variable [DecidableEq ι] [∀ i, Preorder (π i)] {x y : ∀ i, π i} {i : ι} {a b : π i}
end Function
namespace Function
variable [Preorder α] [Nonempty β] {a b : α}
end Function
namespace Subtype
end Subtype
namespace Prod
section LE
variable [LE α] [LE β] {x y : α × β} {a a₁ a₂ : α} {b b₁ b₂ : β}
end LE
section Preorder
variable [Preorder α] [Preorder β] {a a₁ a₂ : α} {b b₁ b₂ : β} {x y : α × β}

theorem lhs_lt_of_lt_of_le (h₁ : x.1 < y.1) (h₂ : x.2 ≤ y.2) : x < y := by simp [lt_iff, *]

end Preorder
end Prod
