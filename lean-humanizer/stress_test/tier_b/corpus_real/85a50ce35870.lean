import Mathlib.LinearAlgebra.RootSystem.Finite.G2

noncomputable section
open FaithfulSMul Function Set Submodule
open List hiding mem_toFinset
variable {ι R M N : Type*} [CommRing R] [AddCommGroup M] [Module R M] [AddCommGroup N] [Module R N]
  (P : RootPairing ι R M N)
namespace RootPairing
section IsG2
variable [P.IsCrystallographic] [P.IsReduced] [P.IsIrreducible]
variable [Finite ι] [CharZero R] [IsDomain R]
end IsG2
section IsNotG2
variable {P}
variable [Finite ι] [CharZero R] [IsDomain R] {i j : ι}
end IsNotG2
namespace EmbeddedG2
variable [P.EmbeddedG2]
variable [Finite ι] [CharZero R] [IsDomain R]

theorem lhs_allRoots_eq_map_allCoeffs :
    allRoots P = allCoeffs.map (Fintype.linearCombination ℤ ![shortRoot P, longRoot P]) := by
  simp [Fintype.linearCombination_apply, neg_add, -neg_add_rev, shortAddLongRoot_eq,
    twoShortAddLongRoot_eq, threeShortAddLongRoot_eq, threeShortAddTwoLongRoot_eq,
    ← Int.cast_smul_eq_zsmul R]

end EmbeddedG2
end RootPairing
end
