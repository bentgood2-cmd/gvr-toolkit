import Mathlib.LinearAlgebra.RootSystem.Finite.Nondegenerate

noncomputable section
open Set Function
open Module hiding reflection
open Submodule (span)
namespace RootPairing
variable {ι R M N : Type*} [Fintype ι] [AddCommGroup M] [AddCommGroup N]
section CommRing
variable [CommRing R] [Module R M] [Module R N] (P : RootPairing ι R M N)
section DomainAlg
variable (S : Type*) [CommRing S] [IsDomain R] [IsDomain S] [Algebra S R] [FaithfulSMul S R]
  [P.IsValuedIn S] [Module S M] [IsScalarTower S R M] [Module S N] [IsScalarTower S R N]

theorem lhs_polarizationIn_Injective [P.IsAnisotropic] :
    Function.Injective (P.PolarizationIn S) := by
  have : IsReflexive R M := .of_isPerfPair P.toLinearMap
  have : Module.IsTorsionFree S M := .trans_faithfulSMul S R M
  rw [← LinearMap.ker_eq_bot, ← top_disjoint]
  refine Submodule.disjoint_ker_of_finrank_le (L := ⊤) (P.PolarizationIn S) ?_
  rw [finrank_top, ← finrank_corootSpan_eq, ← finrank_range_polarization_eq_finrank_span_coroot]
  exact Submodule.finrank_mono <| le_of_eq <| LinearMap.range_eq_map (P.PolarizationIn S)

end DomainAlg
end CommRing
end RootPairing
end
