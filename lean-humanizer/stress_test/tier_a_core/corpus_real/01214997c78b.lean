import Std.Internal.Order.OfProp

universe u v
set_option linter.missingDocs true
open Classical
namespace Lean.Order
open PartialOrder Std.Internal.Order

theorem CompleteLattice.lhs_top_le_ofProp [CompleteLattice l] (p : Prop) : p → (⊤ : l) ⊑ ⌜p⌝ := by
  intro hp
  simp only [CompleteLattice.ofProp, hp, ↓reduceIte]
  exact PartialOrder.rel_refl

end Lean.Order
