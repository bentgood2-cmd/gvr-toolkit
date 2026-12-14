import Mathlib.Analysis.CStarAlgebra.ContinuousFunctionalCalculus.Unique

open Topology
section UniqueUnital
section RCLike
variable {𝕜 A : Type*} [RCLike 𝕜]
end RCLike
section NNReal
open NNReal
variable {X : Type*} [TopologicalSpace X]
namespace ContinuousMap
end ContinuousMap
variable {A : Type*} [Ring A] [StarRing A] [Algebra ℝ A]
namespace StarAlgHom
section IsTopologicalRing
variable [TopologicalSpace A] [IsSemitopologicalRing A]
end IsTopologicalRing
end StarAlgHom
variable [TopologicalSpace A] [IsSemitopologicalRing A]
end NNReal
end UniqueUnital
section UniqueNonUnital
section RCLike
variable {𝕜 A : Type*} [RCLike 𝕜]
end RCLike
section NNReal
open NNReal
variable {X : Type*} [TopologicalSpace X] [Zero X]
namespace ContinuousMapZero
end ContinuousMapZero
variable {A : Type*} [NonUnitalRing A] [StarRing A] [Module ℝ A]
namespace NonUnitalStarAlgHom
open ContinuousMapZero
section IsTopologicalRing
variable [TopologicalSpace A] [IsSemitopologicalRing A]
end IsTopologicalRing

theorem lhs_realContinuousMapZeroOfNNReal_injective :
    Function.Injective (realContinuousMapZeroOfNNReal (X := X) (A := A)) := by
  intro φ ψ h
  ext f
  simpa using congr($h ((ContinuousMapZero.mk ⟨toReal, continuous_coe⟩ rfl).comp f))

end NonUnitalStarAlgHom
end NNReal
end UniqueNonUnital
