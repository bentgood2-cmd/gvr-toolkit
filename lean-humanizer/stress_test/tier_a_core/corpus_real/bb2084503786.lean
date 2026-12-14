import Std.Internal.Order.Product

namespace Lean.Order
open PartialOrder Std.Internal.Order
universe u v w uₗ vₗ wₗ
section Functions

theorem lhs_iSup_apply
    {ι : Sort vₗ} {σ : Type wₗ} {β : Type uₗ} [CompleteLattice β]
    (f : ι → σ → β) (s : σ) :
    (iSup f) s = iSup (fun i => f i s) := by
  apply PartialOrder.rel_antisymm
  · let g : σ → β := fun t => iSup (fun i => f i t)
    have hg : iSup f ⊑ g := by
      apply iSup_le
      intro i t
      exact le_iSup (fun j => f j t) i
    exact hg s
  · apply iSup_le
    intro i
    exact (le_iSup f i) s

end Functions
end Lean.Order
