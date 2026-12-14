import Mathlib.Analysis.Calculus.Deriv.Add

universe u v w
open scoped Topology Filter ENNReal
open Set
variable {𝕜 : Type u} [NontriviallyNormedField 𝕜]
variable {F : Type v} [NormedAddCommGroup F] [NormedSpace 𝕜 F]
variable {f g : 𝕜 → F}
variable {f' g' : F}
variable {x : 𝕜} {s : Set 𝕜} {L : Filter (𝕜 × 𝕜)}
section Add
end Add
section Sum
variable {ι : Type*} {u : Finset ι} {A : ι → 𝕜 → F} {A' : ι → F}
end Sum
section Neg

theorem HasDerivAtFilter.lhs_neg (h : HasDerivAtFilter f f' L) :
    HasDerivAtFilter (-f) (-f') L := by simpa using (HasFDerivAtFilter.neg h).hasDerivAtFilter

end Neg
