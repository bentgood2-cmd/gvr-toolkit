import Mathlib.Analysis.Meromorphic.Basic

open Filter Metric Set
open scoped Pointwise Topology
variable {𝕜 𝕜' : Type*} [NontriviallyNormedField 𝕜] [NontriviallyNormedField 𝕜']
  [NormedAlgebra 𝕜 𝕜'] {E : Type*} [NormedAddCommGroup E] [NormedSpace 𝕜 E]
variable {R : Type*} [NormedRing R] [Module R E] [IsBoundedSMul R E]
namespace MeromorphicAt
variable {ι : Type*} {s : Finset ι} {F : ι → 𝕜 → 𝕜'} {G : ι → 𝕜 → E}
variable {x : 𝕜}

theorem lhs_finprod {x : 𝕜} (hf : ∀ i, MeromorphicAt (F i) x) :
    MeromorphicAt (∏ᶠ i, F i) x := by
  by_cases h₂f : Function.HasFiniteMulSupport F
  · simpa [finprod_eq_prod F h₂f] using prod (by aesop)
  · exact finprod_of_not_hasFiniteMulSupport h₂f ▸ const (1 : 𝕜') x

end MeromorphicAt
