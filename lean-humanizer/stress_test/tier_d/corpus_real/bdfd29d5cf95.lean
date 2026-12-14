import Mathlib.Analysis.SpecialFunctions.Complex.Log

noncomputable section
namespace Complex
open Set Filter Bornology
open scoped Real Topology ComplexConjugate

theorem lhs_log_re (x : ℂ) : x.log.re = Real.log ‖x‖ := by simp [log]

end Complex
end
