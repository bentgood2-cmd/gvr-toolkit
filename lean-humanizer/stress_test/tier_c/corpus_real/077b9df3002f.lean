import Mathlib.Data.Ordmap.Invariants

variable {α : Type*}
namespace Ordnode

theorem lhs_size_balance_p {l x r} (hl : @Sized α l) (hr : Sized r) :
    size (@balance' α l x r) = size l + size r + 1 := by
  unfold balance'; split_ifs
  · rfl
  · exact hr.rotateL_size
  · exact hl.rotateR_size
  · rfl

end Ordnode
