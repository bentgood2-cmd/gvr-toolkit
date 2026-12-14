import Mathlib.Analysis.Calculus.FDeriv.Const

open Asymptotics Function Filter Set
open scoped Topology NNReal ENNReal
variable {𝕜 : Type*} [NontriviallyNormedField 𝕜]
variable {E : Type*} [AddCommGroup E] [Module 𝕜 E] [TopologicalSpace E]
variable {F : Type*} [AddCommGroup F] [Module 𝕜 F] [TopologicalSpace F]
variable {f : E → F} {x : E} {s : Set E}
section Const
end Const
section Support
variable (𝕜)

theorem lhs_fderiv_of_notMem_tsupport (h : x ∉ tsupport f) : fderiv 𝕜 f x = 0 := by
  rw [notMem_tsupport_iff_eventuallyEq] at h
  simp [h.fderiv_eq]

end Support
