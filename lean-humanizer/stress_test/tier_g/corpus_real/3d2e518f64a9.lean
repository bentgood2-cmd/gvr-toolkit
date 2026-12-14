import Mathlib.Geometry.Manifold.Category.MfldCat.OfModel

open CategoryTheory
open scoped Manifold ContDiff
universe u v
namespace ModelWithCorners
variable {𝕜 : Type*} [NontriviallyNormedField 𝕜]
  {E : Type*} [NormedAddCommGroup E] [NormedSpace 𝕜 E]
  {H : Type*} [TopologicalSpace H]
namespace MfldCat
variable {I : ModelWithCorners 𝕜 E H} {n : ℕ∞ω} {M N P : MfldCat I n} {X Y Z : Type u}
  [TopologicalSpace X] [ChartedSpace H X] [IsManifold I n X]
  [TopologicalSpace Y] [ChartedSpace H Y] [IsManifold I n Y]
  [TopologicalSpace Z] [ChartedSpace H Z] [IsManifold I n Z]

theorem lhs_hom_inv_apply (e : M ≅ N) (x : N) : e.hom (e.inv x) = x := by simp

end MfldCat
end ModelWithCorners
