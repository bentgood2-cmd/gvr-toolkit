import Mathlib.MeasureTheory.VectorMeasure.IntegrationByParts

open Filter Set MeasureTheory VectorMeasure
open scoped Topology ENNReal
namespace BoundedVariationOn
variable {α E F G M : Type*} [LinearOrder α] [TopologicalSpace α] [OrderTopology α]
  [SecondCountableTopology α] [MeasurableSpace α] [BorelSpace α]
  [NormedAddCommGroup E] [NormedAddCommGroup F] [NormedAddCommGroup G]
  [PseudoEMetricSpace M]
  {μ : Measure α} {f : α → E}
variable [NormedSpace ℝ E] [CompleteSpace E] [NormedSpace ℝ F] [CompleteSpace F]
  [NormedSpace ℝ G]
variable [DenselyOrdered α] [CompactIccSpace α]
  {f : α → E} {g : α → F} {B : E →L[ℝ] F →L[ℝ] G} {s : Set α} {a b : α}
variable [CompleteSpace G]

theorem lhs_setIntegral_Ioo_leftLim_vectorMeasure_eq_sub
    (hf : BoundedVariationOn f univ) (hg : BoundedVariationOn g univ) (hab : a < b) :
    ∫ᵛ x in Ioo a b, f.leftLim x ∂[B; hg.vectorMeasure] =
      B (f.leftLim b) (g.leftLim b) - B (f.rightLim a) (g.rightLim a)
      - ∫ᵛ x in Ioo a b, g.rightLim x ∂[B.flip; hf.vectorMeasure] := by
  rw [hf.setIntegral_leftLim_vectorMeasure_eq_sub hg]
  simp [hab, hf, hg]

end BoundedVariationOn
