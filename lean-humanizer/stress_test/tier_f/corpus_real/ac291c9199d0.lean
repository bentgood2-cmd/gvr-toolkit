import Mathlib.MeasureTheory.VectorMeasure.Decomposition.Jordan

noncomputable section
open scoped MeasureTheory ENNReal NNReal
variable {α : Type*} [MeasurableSpace α]
namespace MeasureTheory
namespace JordanDecomposition
open Measure VectorMeasure
variable (j : JordanDecomposition α)
end JordanDecomposition
namespace SignedMeasure
open JordanDecomposition Measure Set VectorMeasure
variable {s : SignedMeasure α}
section
variable {u v w : Set α}
open scoped symmDiff
end
end SignedMeasure
namespace JordanDecomposition
open Measure VectorMeasure SignedMeasure Function
end JordanDecomposition
namespace SignedMeasure
open JordanDecomposition

theorem lhs_toJordanDecomposition_smul_real_nonneg (s : SignedMeasure α) (r : ℝ)
    (hr : 0 ≤ r) : (r • s).toJordanDecomposition = r • s.toJordanDecomposition := by
  lift r to ℝ≥0 using hr
  rw [JordanDecomposition.coe_smul, ← toJordanDecomposition_smul]
  rfl

end SignedMeasure
end MeasureTheory
end
