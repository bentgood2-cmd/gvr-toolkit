import Std.Internal.Order.PreservesSup

namespace Lean.Order
open Std.Internal.Order
universe u v w
variable {α : Type u} [CompleteLattice α]
section PProd
variable {β : Type v} [CompleteLattice β]
end PProd
section Prod
variable {β : Type v} [CompleteLattice β]
end Prod
namespace PreservesSup
end PreservesSup

theorem lhs_iSup_meet_le {ι : Type v} {P R : α} {Φ : ι → α} [PreservesSup (meet P)]
    (h : ∀ i, Φ i ⊓ P ⊑ R) : iSup Φ ⊓ P ⊑ R := by
  refine PartialOrder.rel_trans
    (le_meet _ _ _ (meet_le_right _ _) (meet_le_left _ _)) ?_
  show meet P (iSup Φ) ⊑ R
  unfold iSup
  rw [PreservesSup.map_sup (f := meet P)]
  apply sup_le
  rintro y ⟨x, ⟨i, rfl⟩, rfl⟩
  exact PartialOrder.rel_trans
    (le_meet _ _ _ (meet_le_right _ _) (meet_le_left _ _)) (h i)

end Lean.Order
