import Mathlib.Topology.MetricSpace.Similarity

open scoped NNReal
variable {ι ι' : Type*} {P₁ P₂ P₃ : Type*} {v₁ : ι → P₁} {v₂ : ι → P₂} {v₃ : ι → P₃}
section PseudoEMetricSpace
variable [PseudoEMetricSpace P₁] [PseudoEMetricSpace P₂] [PseudoEMetricSpace P₃]
namespace Similar
section Dilation
variable {F}
end Dilation
section Isometry
end Isometry
section Triangle
variable {a b c : P₁} {a' b' c' : P₂}
end Triangle
end Similar
end PseudoEMetricSpace
section PseudoMetricSpace
variable [PseudoMetricSpace P₁] [PseudoMetricSpace P₂]

theorem lhs_similar_iff_exists_pos_pairwise_dist_eq :
    Similar v₁ v₂ ↔ (∃ r : ℝ, 0 < r ∧ Pairwise fun i₁ i₂ ↦ (dist (v₁ i₁) (v₁ i₂) =
      r * dist (v₂ i₁) (v₂ i₂))) := by
  simp_rw [similar_iff_exists_pairwise_dist_eq]
  simp_rw [← pos_iff_ne_zero, NNReal.exists, ← NNReal.coe_pos, NNReal.coe_mk]
  grind

end PseudoMetricSpace
