import Mathlib.Analysis.Normed.Lp.PiLp

open Module Real Set Filter Bornology NNReal ENNReal WithLp
open scoped Uniformity
noncomputable section
namespace PiLp
variable (p : ℝ≥0∞) (𝕜 : Type*) {ι : Type*} (α : ι → Type*) (β : ι → Type*)
section
variable {𝕜 p α}
variable [Semiring 𝕜] [∀ i, SeminormedAddCommGroup (β i)]
variable [∀ i, Module 𝕜 (β i)] (c : 𝕜)
variable (x y : PiLp p β) (i : ι)
end
section Single
variable [DecidableEq ι]
variable {β}
section Zero
variable [∀ i, Zero (β i)]
end Zero
section AddCommGroup
variable [∀ i, AddCommGroup (β i)]
end AddCommGroup
section LinearIndependent
end LinearIndependent
end Single
section DistNorm
variable [Fintype ι]
section EDist
variable [∀ i, EDist (β i)]
variable {β}
end EDist
section EDistProp
variable {β}
variable [∀ i, PseudoEMetricSpace (β i)]
end EDistProp
section Dist
variable [∀ i, Dist (α i)]
variable {α}
end Dist
section Norm
variable [∀ i, Norm (β i)]
variable {p β}
end Norm
end DistNorm
section Aux
variable [Fact (1 ≤ p)] [∀ i, PseudoMetricSpace (α i)] [∀ i, PseudoEMetricSpace (β i)]
variable [Fintype ι]
attribute [local instance] PiLp.pseudoEmetricAux
attribute [local instance] PiLp.pseudoMetricAux
end Aux
section Fintype
variable [hp : Fact (1 ≤ p)]
variable [Fintype ι]
section
variable {β p}
end
section
variable {β p}

theorem lhs_nnNorm_apply_le [∀ i, SeminormedAddCommGroup (β i)] (x : PiLp p β) (i : ι) :
    ‖x i‖₊ ≤ ‖x‖₊ := by
  simpa using nndist_apply_le x 0 i

end
end Fintype
end PiLp
end
