import Mathlib.Geometry.Manifold.VectorField.LieBracket

open Set Function Filter NormedSpace
open scoped Topology Manifold ContDiff
noncomputable section
variable {𝕜 : Type*} [NontriviallyNormedField 𝕜]
  {H : Type*} [TopologicalSpace H] {E : Type*} [NormedAddCommGroup E] [NormedSpace 𝕜 E]
  {I : ModelWithCorners 𝕜 E H}
  {M : Type*} [TopologicalSpace M] [ChartedSpace H M]
  {H' : Type*} [TopologicalSpace H'] {E' : Type*} [NormedAddCommGroup E'] [NormedSpace 𝕜 E']
  {I' : ModelWithCorners 𝕜 E' H'}
  {M' : Type*} [TopologicalSpace M'] [ChartedSpace H' M']
  {f : M → M'} {s t : Set M} {x x₀ : M}
namespace VectorField
section LieBracket
variable {V W V₁ W₁ : Π (x : M), TangentSpace I x}

theorem lhs_mlieBracket_eq_zero_of_eq_zero (hV : V x = 0) (hW : W x = 0) :
    mlieBracket I V W x = 0 := by
  rw [← mlieBracketWithin_univ]
  exact mlieBracketWithin_eq_zero_of_eq_zero hV hW

end LieBracket
end VectorField
end
