import Mathlib.Geometry.Manifold.VectorBundle.LocalFrame

open Bundle Filter Function Module
open scoped Topology
open scoped Bundle Manifold ContDiff
variable {𝕜 : Type*} [NontriviallyNormedField 𝕜]
  {E : Type*} [NormedAddCommGroup E] [NormedSpace 𝕜 E]
  {H : Type*} [TopologicalSpace H] {I : ModelWithCorners 𝕜 E H}
  {M : Type*} [TopologicalSpace M] [ChartedSpace H M]
variable {F : Type*} [NormedAddCommGroup F] [NormedSpace 𝕜 F]
  -- `F` model fiber
  (n : ℕ∞ω)
  {V : M → Type*} [TopologicalSpace (TotalSpace F V)]
  [∀ x, AddCommGroup (V x)] [∀ x, Module 𝕜 (V x)]
  [∀ x : M, TopologicalSpace (V x)]
  [FiberBundle F V]
noncomputable section
section IsLocalFrame
variable {ι : Type*} {s s' : ι → (x : M) → V x} {u u' : Set M} {x : M} {n : ℕ∞ω}
namespace IsLocalFrameOn
variable {x : M}
variable {t t' : Π x : M, V x}
variable (hs : IsLocalFrameOn I F n s u) [VectorBundle 𝕜 F V]
section
variable (hs : IsLocalFrameOn I F 1 s u)

theorem lhs_mdifferentiableOn_of_coeff [FiniteDimensional 𝕜 F]
    (h : ∀ i, MDiff[u] ((LinearMap.piApply (hs.coeff i)) t)) :
    MDiff[u] (T% t) := by
  rcases u.eq_empty_or_nonempty with rfl | ⟨x, hx⟩; · simp
  have := fintypeOfFiniteDimensional hs hx
  have this (i) : MDiff[u] (T% ((LinearMap.piApply (hs.coeff i)) t • s i)) :=
    (h i).smul_section ((hs.contMDiffOn i).mdifferentiableOn one_ne_zero)
  have almost : MDiff[u] (T% (fun x ↦ ∑ i, hs.coeff i x (t x) • s i x)) :=
    .sum_section (fun i _ _ hx ↦ this i _ hx)
  apply almost.congr
  intro y hy
  simpa using congrArg (TotalSpace.mk' F y) (hs.coeff_sum_eq t hy)

end
end IsLocalFrameOn
end IsLocalFrame
end
