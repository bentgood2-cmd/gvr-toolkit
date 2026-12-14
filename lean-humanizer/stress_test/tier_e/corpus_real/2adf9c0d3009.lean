import Mathlib.Analysis.Distribution.SchwartzSpace.Basic

open scoped Nat NNReal ContDiff
variable {ι 𝕜 𝕜' D E F G H V : Type*}
variable [NormedAddCommGroup E] [NormedSpace ℝ E]
variable [NormedAddCommGroup F] [NormedSpace ℝ F]
namespace SchwartzMap
section IsBigO
open Asymptotics Filter
variable (f : 𝓢(E, F))
end IsBigO
section Aux
end Aux
section SeminormAux
end SeminormAux
section SMul
variable [NormedField 𝕜] [NormedSpace 𝕜 F] [SMulCommClass ℝ 𝕜 F] [NormedField 𝕜'] [NormedSpace 𝕜' F]
  [SMulCommClass ℝ 𝕜' F]
end SMul
section Zero
end Zero
section Neg
end Neg
section Add
end Add
section Sub
end Sub
section AddCommGroup
variable (E F)
variable {E F}
end AddCommGroup
section Module
variable [NormedField 𝕜] [NormedSpace 𝕜 F] [SMulCommClass ℝ 𝕜 F]
end Module
section Seminorms
variable [NormedField 𝕜] [NormedSpace 𝕜 F] [SMulCommClass ℝ 𝕜 F]
variable (𝕜)
variable (E F)
variable {𝕜 E F}
end Seminorms
section Topology
variable [NormedField 𝕜] [NormedSpace 𝕜 F] [SMulCommClass ℝ 𝕜 F]
variable (𝕜 E F)
variable {𝕜 E F}
end Topology
section HasCompactSupport
end HasCompactSupport
section CLM
variable [NormedField 𝕜] [NormedField 𝕜']
variable [NormedAddCommGroup D] [NormedSpace ℝ D]
variable [NormedSpace 𝕜 E] [SMulCommClass ℝ 𝕜 E]
variable [NormedAddCommGroup G] [NormedSpace ℝ G] [NormedSpace 𝕜' G] [SMulCommClass ℝ 𝕜' G]
variable {σ : 𝕜 →+* 𝕜'}
end CLM
section EvalCLM
variable [NormedField 𝕜]
variable [NormedAddCommGroup G] [NormedSpace ℝ G] [NormedSpace 𝕜 G] [SMulCommClass ℝ 𝕜 G]
end EvalCLM
section Multiplication
variable [NontriviallyNormedField 𝕜] [NormedAlgebra ℝ 𝕜]
  [NormedAddCommGroup D] [NormedSpace ℝ D]
  [NormedAddCommGroup G] [NormedSpace ℝ G]
  [NormedSpace 𝕜 F]
section bilin
variable [NormedSpace 𝕜 E] [NormedSpace 𝕜 G]
end bilin
section smul
variable {𝕜' : Type*} [RCLike 𝕜'] [NormedSpace 𝕜' F]
end smul
section pairing
variable [NormedSpace 𝕜 E] [NormedSpace 𝕜 G]
end pairing
open ContinuousLinearMap
end Multiplication
section Comp
variable (𝕜)
variable [RCLike 𝕜]
variable [NormedAddCommGroup D] [NormedSpace ℝ D]
variable [NormedSpace 𝕜 F]
variable [NontriviallyNormedField 𝕜'] [NormedAlgebra ℝ 𝕜'] [NormedSpace 𝕜' F]
end Comp
section Postcomp
variable [RCLike 𝕜]
  [NormedSpace 𝕜 F]
  [NormedAddCommGroup G] [NormedSpace ℝ G] [NormedSpace 𝕜 G]
  [NormedAddCommGroup H] [NormedSpace ℝ H] [NormedSpace 𝕜 H]
end Postcomp
section Translate
variable [RCLike 𝕜] [NormedSpace 𝕜 F]
end Translate
section Integration
open Real Filter MeasureTheory MeasureTheory.Measure Module
variable [RCLike 𝕜]
variable [NormedAddCommGroup D] [NormedSpace ℝ D]
variable [NormedAddCommGroup V] [NormedSpace ℝ V] [NormedSpace 𝕜 V]
variable [MeasurableSpace D]
variable {μ : Measure D} [hμ : HasTemperateGrowth μ]
attribute [local instance 101] secondCountableTopologyEither_of_left
variable [BorelSpace D] [SecondCountableTopology D]
end Integration
section BoundedContinuousFunction
open scoped BoundedContinuousFunction
variable (𝕜 E F)
variable [RCLike 𝕜] [NormedSpace 𝕜 F] [SMulCommClass ℝ 𝕜 F]
end BoundedContinuousFunction
section ZeroAtInfty
open scoped ZeroAtInfty
variable [ProperSpace E]
variable (𝕜 E F)
variable [RCLike 𝕜] [NormedSpace 𝕜 F]
end ZeroAtInfty
section Lp
open MeasureTheory
open scoped NNReal ENNReal
variable [NormedAddCommGroup D] [MeasurableSpace D] [MeasurableSpace E] [OpensMeasurableSpace E]
  [NormedField 𝕜] [NormedSpace 𝕜 F] [SMulCommClass ℝ 𝕜 F]
variable [SecondCountableTopologyEither E F]

theorem lhs_norm_toLp_top_le {f : 𝓢(E, F)} {μ : Measure E} [hμ : μ.HasTemperateGrowth] :
    ‖f.toLp ⊤ μ‖ ≤ SchwartzMap.seminorm ℝ 0 0 f := by
  rw [norm_toLp, ← ENNReal.ofReal_le_ofReal_iff (by positivity),
    ENNReal.ofReal_toReal (memLp_top f μ).eLpNorm_ne_top]
  rw [eLpNorm_exponent_top f.continuous.aestronglyMeasurable]
  exact eLpNormEssSup_le_of_ae_bound <| .of_forall <| norm_le_seminorm ℝ f

end Lp
end SchwartzMap
