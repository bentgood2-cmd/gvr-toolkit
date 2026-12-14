import Mathlib.LinearAlgebra.Matrix.Symmetrizable

namespace Matrix
variable {ι κ R : Type*} {M N : Matrix ι ι R}
section IsSymmetrizable

theorem IsSymmetrizable.lhs_apply_eq_zero_iff [MonoidWithZero R] (h : M.IsSymmetrizable) {i j : ι} :
    M i j = 0 ↔ M j i = 0 := by
  obtain ⟨d, hd, h⟩ := h
  refine ⟨fun hij ↦ ?_, fun hij ↦ ?_⟩
  · exact (mem_nonZeroDivisors_iff.mp (hd j)).left (M j i) <| mul_zero (d i) ▸ hij ▸ h j i
  · exact (mem_nonZeroDivisors_iff.mp (hd i)).left (M i j) <| mul_zero (d j) ▸ hij ▸ h i j

end IsSymmetrizable
end Matrix
