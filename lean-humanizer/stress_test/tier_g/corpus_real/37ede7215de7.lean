import Mathlib.Analysis.Normed.Operator.Fredholm.Basic

open Topology Submodule LinearMap Function
open Set (MapsTo)
open LinearMap.FiniteRangeSetoid
namespace ContinuousLinearMap
section TVS
variable {𝕜 E F G : Type*} [NontriviallyNormedField 𝕜]
    [AddCommGroup E] [AddCommGroup F] [AddCommGroup G]
    [Module 𝕜 E] [Module 𝕜 F] [Module 𝕜 G]
    [TopologicalSpace E] [TopologicalSpace F] [TopologicalSpace G]
section DefTFAE
section IsFredholm
end IsFredholm
section FredholmPackage

theorem FredholmPackage.lhs_equiv_eq_restrict {u : E →L[𝕜] F} (pkg : FredholmPackage u) :
    pkg.equiv = u.restrict pkg.mapsTo := by
  ext x
  simp [pkg.eq_equiv]

end FredholmPackage
end DefTFAE
end TVS
end ContinuousLinearMap
