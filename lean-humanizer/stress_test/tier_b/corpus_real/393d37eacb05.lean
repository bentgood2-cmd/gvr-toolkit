import Mathlib.Algebra.Order.Monoid.Lex

namespace MonoidHom
variable {α β : Type*} [Monoid α] [Preorder α] [Monoid β] [Preorder β]
end MonoidHom
namespace OrderMonoidHom
variable (α β : Type*) [Monoid α] [PartialOrder α] [Monoid β] [Preorder β]

theorem lhs_inlₗ_mul_inrₗ_eq_toLex (m : α) (n : β) : inlₗ α β m * inrₗ α β n = toLex (m, n) := by
  simp [← toLex_mul]

end OrderMonoidHom
