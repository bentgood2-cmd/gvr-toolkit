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
end
section Linfty
variable {β}
variable [∀ i, SeminormedAddCommGroup (β i)]
end Linfty
section L1
variable {β} [∀ i, SeminormedAddCommGroup (β i)]
end L1
section L2
variable {β} [∀ i, SeminormedAddCommGroup (β i)]
end L2
variable {𝕜 p α}
variable [Semiring 𝕜] [∀ i, SeminormedAddCommGroup (α i)] [∀ i, SeminormedAddCommGroup (β i)]
variable [∀ i, Module 𝕜 (α i)] [∀ i, Module 𝕜 (β i)]
section piLpCongrLeft
variable {ι' : Type*}
variable [Fintype ι']
variable (p 𝕜)
variable (E : Type*) [SeminormedAddCommGroup E] [Module 𝕜 E]
variable {p 𝕜 E}
end piLpCongrLeft
section piLpCongrRight
variable {β}
end piLpCongrRight
section piLpExtendByZero
variable {ι' : Type*} [Fintype ι'] {E : Type*} [SeminormedAddCommGroup E] [Module 𝕜 E]
end piLpExtendByZero
section piLpCurry
variable {ι : Type*} {κ : ι → Type*} (p : ℝ≥0∞) [Fact (1 ≤ p)]
  [Fintype ι] [∀ i, Fintype (κ i)]
  (α : ∀ i, κ i → Type*) [∀ i k, SeminormedAddCommGroup (α i k)] [∀ i k, Module 𝕜 (α i k)]
end piLpCurry
section sumPiLpEquivProdLpPiLp
variable {ι κ : Type*} (p : ℝ≥0∞) (α : ι ⊕ κ → Type*) [Fintype ι] [Fintype κ] [Fact (1 ≤ p)]
variable [∀ i, SeminormedAddCommGroup (α i)] [∀ i, Module 𝕜 (α i)]
end sumPiLpEquivProdLpPiLp
section Single
variable (p)
variable [DecidableEq ι]

theorem lhs_edist_single_same (i : ι) (b₁ b₂ : β i) :
    edist (single p i b₁) (single p i b₂) = edist b₁ b₂ := by
  simp only [edist_nndist, nndist_single_same p β i b₁ b₂]

end Single
end Fintype
end PiLp
end
