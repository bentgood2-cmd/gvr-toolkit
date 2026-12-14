import Mathlib.Order.CompleteLattice.Group

variable {α : Type*} {ι : Sort*} {κ : ι → Sort*}
  [CompleteLattice α] [Mul α] [MulLeftMono α] [MulRightMono α]

theorem lhs_iSup₂_mul_le (u v : (i : ι) → κ i → α) :
    ⨆ (i) (j), u i j * v i j ≤ (⨆ (i) (j), u i j) * ⨆ (i) (j), v i j := by
  refine le_trans ?_ (iSup_mul_le ..)
  gcongr
  exact iSup_mul_le ..

