import Std.Internal.Order.Product

namespace Lean.Order
open PartialOrder Std.Internal.Order
universe u v w uₗ vₗ wₗ
section Functions
section
variable {l : Type uₗ} [CompleteLattice l]
end
end Functions
section PProd
variable {α : Type u} [CompleteLattice α] {β : Type v} [CompleteLattice β]

theorem lhs_pprod_le {p q : α ×' β} (h₁ : p.1 ⊑ q.1) (h₂ : p.2 ⊑ q.2) : p ⊑ q := by
  exact ⟨h₁, h₂⟩

end PProd
end Lean.Order
