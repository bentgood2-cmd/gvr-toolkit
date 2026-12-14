import Mathlib.Analysis.LocallyConvex.BalancedCoreHull

open Set Pointwise Filter
open scoped Topology
variable {𝕜 E ι : Type*}
section balancedHull
section SeminormedRing
variable [SeminormedRing 𝕜]
section SMul
variable (𝕜) [SMul 𝕜 E] {s t : Set E} {x : E}
variable {𝕜}
end SMul
section Module
variable [AddCommGroup E] [Module 𝕜 E] {s : Set E} {x : E}

theorem Balanced.lhs_zero_mem (hs : Balanced 𝕜 s) (hs_nonempty : s.Nonempty) : (0 : E) ∈ s := by
  rw [← hs.balancedCore_eq] at hs_nonempty
  exact balancedCore_nonempty_iff.mp hs_nonempty

end Module
end SeminormedRing
end balancedHull
