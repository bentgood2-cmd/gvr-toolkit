import Mathlib.Analysis.Normed.Lp.ProdLp

open Real Set Filter Bornology NNReal ENNReal
open scoped Uniformity
noncomputable section
variable (p : ℝ≥0∞) (𝕜 α β : Type*)
namespace WithLp
section algebra
variable {p 𝕜 α β}
variable [Semiring 𝕜] [AddCommGroup α] [AddCommGroup β]
variable (x y : WithLp p (α × β)) (c : 𝕜)
variable [Module 𝕜 α] [Module 𝕜 β]
variable (p 𝕜 α β)
end algebra
section equiv
variable {p α β}
end equiv
section DistNorm
section EDist
variable [EDist α] [EDist β]
variable {p α β}
end EDist
section EDistProp
variable {α β}
variable [PseudoEMetricSpace α] [PseudoEMetricSpace β]
end EDistProp
section Dist
variable [Dist α] [Dist β]
variable {p α β}
end Dist
section Norm
variable [Norm α] [Norm β]
variable {p α β}
end Norm
end DistNorm
section Aux
variable [hp : Fact (1 ≤ p)]
attribute [local instance] WithLp.prodPseudoEMetricAux
variable {α β}
variable (α β)
attribute [local instance] WithLp.prodPseudoMetricAux
end Aux
section TopologicalSpace
variable [TopologicalSpace α] [TopologicalSpace β]
variable [T0Space α] [T0Space β]
variable [SecondCountableTopology α] [SecondCountableTopology β]
end TopologicalSpace
section UniformSpace
variable [UniformSpace α] [UniformSpace β]
variable [CompleteSpace α] [CompleteSpace β]
end UniformSpace
section ContinuousLinearEquiv
variable [TopologicalSpace α] [TopologicalSpace β]
variable [Semiring 𝕜] [AddCommGroup α] [AddCommGroup β]
variable [Module 𝕜 α] [Module 𝕜 β]
end ContinuousLinearEquiv
variable [hp : Fact (1 ≤ p)]
variable {p α β}
variable (p α β)
section
variable {β p}
end
section norm_of
variable {p α β}
variable [SeminormedAddCommGroup α] [SeminormedAddCommGroup β]
section L1
end L1
section L2
end L2
end norm_of
variable [SeminormedAddCommGroup α] [SeminormedAddCommGroup β]
section Single
end Single
section IsBoundedSMul
variable [SeminormedRing 𝕜] [Module 𝕜 α] [Module 𝕜 β] [IsBoundedSMul 𝕜 α] [IsBoundedSMul 𝕜 β]
variable {𝕜 p α β}
end IsBoundedSMul
section SeminormedAddCommGroup
open ENNReal
variable {p : ℝ≥0∞} {α β}

theorem lhs_idemFst_compl : (1 : AddMonoid.End (WithLp p (α × β))) - idemFst = idemSnd := by
  rw [← idemFst_add_idemSnd, add_sub_cancel_left]

end SeminormedAddCommGroup
end WithLp
end
