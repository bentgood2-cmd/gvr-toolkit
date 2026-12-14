import Mathlib.LinearAlgebra.RootSystem.Finite.CanonicalBilinear

open Set Function
open Module hiding reflection
open Submodule (span)
noncomputable section
variable {ι R M N : Type*}
namespace RootPairing
variable [CommRing R] [AddCommGroup M] [Module R M] [AddCommGroup N] [Module R N]
  (P : RootPairing ι R M N)
section Fintype
variable [Fintype ι]
end Fintype
section IsValuedIn
variable (S : Type*) [CommRing S] [Algebra S R] [FaithfulSMul S R] [Module S M]
  [IsScalarTower S R M] [Module S N] [IsScalarTower S R N] [P.IsValuedIn S] [Fintype ι] {i j : ι}
end IsValuedIn
section MoreFintype
variable [Fintype ι]
end MoreFintype
section IsValuedInOrdered
variable (S : Type*) [CommRing S] [LinearOrder S] [IsStrictOrderedRing S]
  [Algebra S R] [FaithfulSMul S R] [Module S M]
  [IsScalarTower S R M] [P.IsValuedIn S] [Fintype ι] {i j : ι}
variable [Finite ι]

theorem lhs_pairingIn_lt_zero_iff :
    P.pairingIn S i j < 0 ↔ P.pairingIn S j i < 0 := by
  simpa using P.zero_lt_pairingIn_iff' S (i := i) (j := P.reflectionPerm j j)

end IsValuedInOrdered
end RootPairing
end
