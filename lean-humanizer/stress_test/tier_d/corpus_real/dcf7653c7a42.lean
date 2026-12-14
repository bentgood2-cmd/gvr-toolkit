import Mathlib.MeasureTheory.Integral.FinMeasAdditive

noncomputable section
open Set Filter ENNReal Finset
namespace MeasureTheory
variable {α E F F' G 𝕜 : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
  [NormedAddCommGroup F] [NormedSpace ℝ F] [NormedAddCommGroup F'] [NormedSpace ℝ F']
  [NormedAddCommGroup G] {m : MeasurableSpace α} {μ : Measure α}
local infixr:25 " →ₛ " => SimpleFunc
section FinMeasAdditive
namespace FinMeasAdditive
variable {β : Type*} {T T' : Set α → β}
section AddMonoid
variable [AddMonoid β]
end AddMonoid
section AddCommMonoid
variable [AddCommMonoid β]
end AddCommMonoid
end FinMeasAdditive
namespace DominatedFinMeasAdditive
variable {β : Type*} [SeminormedAddCommGroup β] {T T' : Set α → β} {C C' : ℝ}
end DominatedFinMeasAdditive
end FinMeasAdditive
namespace SimpleFunc

theorem lhs_setToSimpleFunc_smul_left {m : MeasurableSpace α} (T : Set α → F →L[ℝ] F') (c : ℝ)
    (f : α →ₛ F) : setToSimpleFunc (fun s => c • T s) f = c • setToSimpleFunc T f := by
  simp_rw [setToSimpleFunc, _root_.smul_apply, smul_sum]

end SimpleFunc
end MeasureTheory
end
