import Mathlib.MeasureTheory.Integral.Lebesgue.Add

set_option doc.verso true
set_option doc.verso.suggestions false
namespace MeasureTheory
open Set Filter ENNReal NNReal SimpleFunc
open scoped Topology
variable {α β : Type*} {m : MeasurableSpace α} {μ : Measure α}
local infixr:25 " →ₛ " => SimpleFunc
section MonotoneConvergence
end MonotoneConvergence
section Add
end Add
section Mul

theorem lhs_lintegral_mul_const (r : ℝ≥0∞) {f : α → ℝ≥0∞} (hf : Measurable f) :
    ∫⁻ a, f a * r ∂μ = (∫⁻ a, f a ∂μ) * r := by simp_rw [mul_comm, lintegral_const_mul r hf]

end Mul
end MeasureTheory
