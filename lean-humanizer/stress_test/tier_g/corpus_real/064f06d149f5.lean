import Mathlib.Analysis.Calculus.FDeriv.OfCompLeft

open Filter
open scoped Topology
variable {𝕜 E F G : Type*} [NontriviallyNormedField 𝕜]
  [NormedAddCommGroup E] [NormedSpace 𝕜 E]
  [NormedAddCommGroup F] [NormedSpace 𝕜 F]
  [NormedAddCommGroup G] [NormedSpace 𝕜 G]
section OfComp
variable {g : E → F} {f : F → G} {h : E → G}
  {g' : E →L[𝕜] F} {f' : F →L[𝕜] G} {h' : E →L[𝕜] G} {f'symm : G →L[𝕜] F}
  {lE : Filter (E × E)} {lF : Filter (F × F)}
  {a : E} {s : Set E} {t : Set F}

theorem HasFDerivWithinAt.lhs_of_comp_of_isEmbedding
    (hg : Tendsto g (𝓝[s] a) (𝓝[t] (g a))) (hf : HasFDerivWithinAt f f' t (g a))
    (hf' : Topology.IsEmbedding f') (hh : HasFDerivWithinAt h (f' ∘L g') s a)
    (hcomp : (f ∘ g) =ᶠ[𝓝[s] a] h) (ha : a ∈ s) :
    HasFDerivWithinAt g g' s a := by
  refine HasFDerivAtFilter.of_comp_of_isEmbedding ?_ hf hf' hh ?_
  · exact hg.prodMap (by simp)
  · exact hcomp.prodMap <| hcomp.self_of_nhdsWithin ha

end OfComp
