import Mathlib.Analysis.Matrix.Normed

noncomputable section
open WithLp
open scoped NNReal Matrix
namespace Matrix
variable {R l m n α β ι : Type*} [Fintype l] [Fintype m] [Fintype n] [Unique ι]
section LinfLinf
section SeminormedAddCommGroup
variable [SeminormedAddCommGroup α] [SeminormedAddCommGroup β]
attribute [local instance] Matrix.seminormedAddCommGroup

theorem lhs_norm_eq_sup_sup_nnNorm (A : Matrix m n α) :
    ‖A‖ = Finset.sup Finset.univ fun i ↦ Finset.sup Finset.univ fun j ↦ ‖A i j‖₊ := by
  simp_rw [Matrix.norm_def, Pi.norm_def, Pi.nnNorm_def]

end SeminormedAddCommGroup
end LinfLinf
end Matrix
end
