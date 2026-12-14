import Mathlib.Analysis.Complex.UnitDisc.Basic

open Set Function Metric Filter
open scoped ComplexConjugate Topology
noncomputable section
namespace Complex
open UnitDisc
namespace UnitDisc
end UnitDisc
namespace UnitClosedDisc

theorem lhs_continuous_pow (n : ℕ) : Continuous (· ^ n : 𝕔𝔻 → 𝕔𝔻) := by
  simp only [isEmbedding_coe.continuous_iff, Function.comp_def, coe_pow]
  fun_prop

end UnitClosedDisc
end Complex
end
