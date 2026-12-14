import Mathlib.MeasureTheory.Function.LpSpace.Basic

noncomputable section
open MeasureTheory Filter
open scoped NNReal ENNReal
variable {α 𝕜 𝕜' E F : Type*} {m : MeasurableSpace α} {p : ℝ≥0∞} {μ : Measure α}
  [NormedAddCommGroup E] [NormedAddCommGroup F]
namespace MeasureTheory
namespace MemLp
end MemLp
namespace Lp
variable (E p μ)
variable {E p μ}
section IsBoundedSMul
variable [NormedRing 𝕜] [NormedRing 𝕜'] [Module 𝕜 E] [Module 𝕜' E]
variable [IsBoundedSMul 𝕜 E] [IsBoundedSMul 𝕜' E]
variable (𝕜 E p μ)
variable {𝕜 E p μ}
end IsBoundedSMul
section NormedSpace
variable {𝕜 : Type*} [NormedField 𝕜] [NormedSpace 𝕜 E]
end NormedSpace
end Lp
namespace MemLp
variable {𝕜 : Type*} [NormedRing 𝕜] [Module 𝕜 E] [IsBoundedSMul 𝕜 E]
end MemLp
variable {ε : Type*} [TopologicalSpace ε] [ContinuousENorm ε]
namespace Lp
variable {β : Type*} [MeasurableSpace β] {μb : MeasureTheory.Measure β} {f : α → β}
variable (𝕜 : Type*) [NormedRing 𝕜] [Module 𝕜 E] [IsBoundedSMul 𝕜 E]
end Lp
end MeasureTheory
open MeasureTheory
section Composition
variable {g : E → F} {c : ℝ≥0}
namespace LipschitzWith
end LipschitzWith
namespace ContinuousLinearMap
variable {𝕜 𝕜' : Type*} [NontriviallyNormedField 𝕜] [NontriviallyNormedField 𝕜'] [NormedSpace 𝕜 E]
  [NormedSpace 𝕜' F]
variable {σ : 𝕜 →+* 𝕜'} [RingHomIsometric σ]
section RCLike
variable {K : Type*} [RCLike K]
end RCLike
variable (μ p)
variable {μ p}
section Bilinear
variable {F G : Type*} [NormedAddCommGroup F] [NormedSpace 𝕜 F]
  [NormedAddCommGroup G] [NormedSpace 𝕜 G]
end Bilinear
end ContinuousLinearMap
namespace MeasureTheory.Lp
section LpToLpOfMeasureLeSMul
variable [NormedSpace ℝ E] {ν : Measure α} {c : ℝ≥0∞}
end LpToLpOfMeasureLeSMul
section PosPart

theorem lhs_continuous_negPart [Fact (1 ≤ p)] : Continuous fun f : Lp ℝ p μ => negPart f := by
  unfold negPart
  exact continuous_posPart.comp continuous_neg

end PosPart
end MeasureTheory.Lp
end Composition
end
