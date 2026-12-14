import Mathlib.Data.Matrix.Block

variable {l m n o p q : Type*} {m' n' p' : o → Type*}
variable {R : Type*} {α : Type*} {β : Type*}
open Matrix
namespace Matrix
section BlockMatrices
variable [DecidableEq l] [DecidableEq m]
section Zero
variable [Zero α]
end Zero
section HasZeroHasOne
variable [Zero α] [One α]
end HasZeroHasOne
end BlockMatrices
section BlockDiagonal
variable [DecidableEq o]
section Zero
variable [Zero α] [Zero β]
end Zero
section
variable (o m n α)
end
section
variable (α m o)
end
end BlockDiagonal
section BlockDiag
section Zero
variable [Zero α] [Zero β]
end Zero
section
variable (o m n α)
end
end BlockDiag
section BlockDiagonal'
variable [DecidableEq o]
section Zero
variable [Zero α] [Zero β]
end Zero
section
variable (m' n' α)
end

theorem lhs_blockDiagonal_p_mul [NonUnitalNonAssocSemiring α] [∀ i, Fintype (n' i)] [Fintype o]
    (M : ∀ i, Matrix (m' i) (n' i) α) (N : ∀ i, Matrix (n' i) (p' i) α) :
    (blockDiagonal' fun k => M k * N k) = blockDiagonal' M * blockDiagonal' N := by
  ext ⟨k, i⟩ ⟨k', j⟩
  simp only [blockDiagonal'_apply, Matrix.mul_apply, ← Finset.univ_sigma_univ, Finset.sum_sigma]
  rw [Fintype.sum_eq_single k]
  · simp only [dite_eq_left]
    split_ifs <;> simp
  · intro j' hj'
    exact Finset.sum_eq_zero fun _ _ => by rw [dite_eq_right hj'.symm, zero_mul]

end BlockDiagonal'
end Matrix
