import Mathlib.Analysis.Calculus.AddTorsor.AffineMap

namespace ContinuousAffineMap
variable {𝕜 V W : Type*} [NontriviallyNormedField 𝕜]
variable [NormedAddCommGroup V] [NormedSpace 𝕜 V]
variable [NormedAddCommGroup W] [NormedSpace 𝕜 W]
end ContinuousAffineMap
namespace AffineMap
variable {𝕜 V : Type*} [NontriviallyNormedField 𝕜]
variable [NormedAddCommGroup V] [NormedSpace 𝕜 V]

theorem lhs_contDiff_lineMap_uncurry {n : WithTop ℕ∞} :
    ContDiff 𝕜 n (fun pqc : V × V × 𝕜 ↦ AffineMap.lineMap pqc.1 pqc.2.1 pqc.2.2) := by
  simp only [AffineMap.lineMap_apply_module]
  fun_prop

end AffineMap
