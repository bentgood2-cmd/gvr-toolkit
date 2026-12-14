import Mathlib.LinearAlgebra.RootSystem.Finite.Lemmas

open Function Set
open Submodule (span)
open FaithfulSMul (algebraMap_injective)
variable {ι R M N : Type*} [CommRing R] [AddCommGroup M] [Module R M] [AddCommGroup N] [Module R N]
namespace RootPairing
variable (P : RootPairing ι R M N) [Finite ι]
local notation "Φ" => range P.root
local notation "α" => P.root
variable [CharZero R] [P.IsCrystallographic] (i j : ι)
variable [IsDomain R]
open scoped IsDomain
variable {i j}

theorem lhs_exists_coroot_sub_coroot_eq_zsmul {k : ι}
    (hk : P.root k = P.root j - P.root i) (hij : P.pairingIn ℤ i j ≤ 0) :
    ∃ n : ℤ, 2 ≤ n ∧ P.coroot j - P.coroot i = n • P.coroot k := by
  have _i : Module.IsReflexive R M := .of_isPerfPair P.toLinearMap
  have hne := (P.pairingIn_two_two_iff ℤ k j).not.mpr fun h ↦ P.ne_zero i <| by grind
  have : 2 = P.pairingIn ℤ k j + P.pairingIn ℤ i j := by
    simpa using pairingIn_eq_add_of_root_eq_add (S := ℤ) (j := j) <| sub_eq_iff_eq_add.mp hk.symm
  have hjk : P.pairingIn ℤ j k = 1 := by
    have := P.pairingIn_pairingIn_mem_set_of_isCrystallographic k j
    simp only [mem_insert_iff, mem_singleton_iff, Prod.mk.injEq] at this
    omega
  replace hjk : P.reflectionPerm k j = i := P.root.injective <| by
    simp [reflection_apply_root' ℤ, hjk, hk]
  refine ⟨P.pairingIn ℤ k j, by lia, ?_⟩
  simp [← hjk, coreflection_apply_coroot, ← P.algebraMap_pairingIn ℤ, Int.cast_smul_eq_zsmul]

end RootPairing
