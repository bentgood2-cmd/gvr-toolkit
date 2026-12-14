import Mathlib.MeasureTheory.Measure.CharacteristicFunction.TaylorExpansion

open Complex Set VectorFourier
open scoped ProbabilityTheory Nat RealInnerProductSpace Topology
namespace MeasureTheory
section InnerProductSpace
variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
  [MeasurableSpace E] [BorelSpace E] [SecondCountableTopology E]
  {μ : Measure E} [IsFiniteMeasure μ]

theorem lhs_contDiff_charFun_p {n : ℕ∞} (hint : ∀ (k : ℕ), MemLp id k μ) :
    ContDiff ℝ n (charFun μ) := by
  simp_rw [funext charFun_eq_fourierIntegral']
  refine (contDiff_fourierIntegral (L := innerSL ℝ) fun k hk ↦ ?_).comp (by fun_prop)
  simp only [Pi.one_apply, one_mem, CStarRing.norm_of_mem_unitary, mul_one]
  refine MemLp.integrable_norm_pow' ((hint k).mono_exponent (by simp_all))

end InnerProductSpace
end MeasureTheory
