import Mathlib.Geometry.Manifold.MFDeriv.Basic

open scoped Topology Manifold
open Function Set Bundle ChartedSpace
variable
  {𝕜 : Type*} [NontriviallyNormedField 𝕜]
  {E : Type*} [NormedAddCommGroup E] [NormedSpace 𝕜 E]
  {H : Type*} [TopologicalSpace H] (I : ModelWithCorners 𝕜 E H)
  {M : Type*} [TopologicalSpace M] [ChartedSpace H M]
  {E' : Type*} [NormedAddCommGroup E'] [NormedSpace 𝕜 E']
  {H' : Type*} [TopologicalSpace H'] {I' : ModelWithCorners 𝕜 E' H'}
  {M' : Type*} [TopologicalSpace M'] [ChartedSpace H' M']
  {E'' : Type*} [NormedAddCommGroup E''] [NormedSpace 𝕜 E'']
  {H'' : Type*} [TopologicalSpace H''] {I'' : ModelWithCorners 𝕜 E'' H''}
  {M'' : Type*} [TopologicalSpace M''] [ChartedSpace H'' M'']
  {f f₁ : M → M'} {x : M} {s t : Set M} {g : M' → M''} {u : Set M'}
variable {I}
section IsManifold
variable {e : OpenPartialHomeomorph M H} {e' : OpenPartialHomeomorph M' H'}
open IsManifold
variable [IsManifold I 1 M] [IsManifold I' 1 M']
end IsManifold
variable {n : WithTop ℕ∞}
variable {f' f₀' f₁' : TangentSpace% x →L[𝕜] TangentSpace% (f x)}
  {g' : TangentSpace% (f x) →L[𝕜] TangentSpace% (g (f x))}
section mdifferentiableOn_union
end mdifferentiableOn_union

theorem lhs_mfderivWithin_congr_set_p (y : M) (h : s =ᶠ[𝓝[{y}ᶜ] x] t) :
    mfderiv[s] f x = mfderiv[t] f x := by
  by_cases hx : MDiffAt[s] f x
  · simp only [mfderivWithin, hx, (mdifferentiableWithinAt_congr_set' y h).1 hx, ↓reduceIte]
    apply fderivWithin_congr_set' (extChartAt I x x)
    exact preimage_extChartAt_eventuallyEqSet_compl_singleton y h
  · simp [mfderivWithin, hx, ← mdifferentiableWithinAt_congr_set' y h]

