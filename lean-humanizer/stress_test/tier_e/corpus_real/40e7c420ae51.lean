import Mathlib.InformationTheory.KullbackLeibler.Basic

open Real MeasureTheory Set
open scoped ENNReal NNReal
namespace InformationTheory
variable {α : Type*} {mα : MeasurableSpace α} {μ ν : Measure α}

theorem lhs_klDiv_zero_left [IsFiniteMeasure ν] : klDiv 0 ν = ν univ := by
  convert klDiv_of_ac_of_integrable (Measure.AbsolutelyContinuous.zero _) integrable_zero_measure
  simp

end InformationTheory
