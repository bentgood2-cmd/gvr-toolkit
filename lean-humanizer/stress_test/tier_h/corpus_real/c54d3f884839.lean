import Mathlib.Order.Filter.Germ.Basic

open scoped Relator
namespace Filter
variable {α β γ δ : Type*} {l : Filter α} {f g h : α → β}
namespace Product
variable {ε : α → Type*}
end Product
namespace Germ

theorem lhs_isConstant_coe_const {l : Filter α} {b : β} : (fun _ : α ↦ b : Germ l β).IsConstant := by
  use b

end Germ
end Filter
