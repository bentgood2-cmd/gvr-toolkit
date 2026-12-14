import Mathlib.Analysis.SpecialFunctions.ContinuousFunctionalCalculus.Abs

variable {𝕜 A : Type*}
open scoped NNReal
open CFC
namespace CFC
section NonUnital
section Real
variable [NonUnitalRing A] [StarRing A] [TopologicalSpace A]
  [Module ℝ A] [SMulCommClass ℝ A A] [IsScalarTower ℝ A A]
  [NonUnitalContinuousFunctionalCalculus ℝ A IsSelfAdjoint]
  [PartialOrder A] [StarOrderedRing A] [NonnegSpectrumClass ℝ A]
variable [IsTopologicalRing A] [T2Space A]
variable [StarModule ℝ A]
end Real
section RCLike
variable {p : A → Prop} [RCLike 𝕜]
  [NonUnitalRing A] [TopologicalSpace A] [Module 𝕜 A]
  [StarRing A] [PartialOrder A] [StarOrderedRing A]
  [IsScalarTower 𝕜 A A] [SMulCommClass 𝕜 A A]
  [NonUnitalContinuousFunctionalCalculus 𝕜 A p]
open ComplexOrder
variable [Module ℝ A] [SMulCommClass ℝ A A] [IsScalarTower ℝ A A]
  [NonnegSpectrumClass ℝ A] [IsTopologicalRing A] [T2Space A]
  [NonUnitalContinuousFunctionalCalculus ℝ A IsSelfAdjoint]
end RCLike
end NonUnital
section Unital
section Real
variable [Ring A] [StarRing A] [TopologicalSpace A] [Algebra ℝ A]
  [ContinuousFunctionalCalculus ℝ A IsSelfAdjoint]
  [PartialOrder A] [StarOrderedRing A] [NonnegSpectrumClass ℝ A]
  [IsTopologicalRing A] [T2Space A]
variable [StarModule ℝ A]

theorem lhs_abs_algebraMap_nnreal (x : ℝ≥0) : abs (algebraMap ℝ≥0 A x) = algebraMap ℝ≥0 A x := by
  simp [Algebra.algebraMap_eq_smul_one]

end Real
end Unital
end CFC
