import Mathlib.LinearAlgebra.RootSystem.GeckConstruction.Basic

noncomputable section
open Function Set Submodule
open scoped Matrix
attribute [local simp] Matrix.mul_apply Matrix.one_apply Matrix.diagonal_apply
namespace RootPairing.GeckConstruction
variable {ι R M N : Type*} [CommRing R]
  [AddCommGroup M] [Module R M] [AddCommGroup N] [Module R N]
  {P : RootPairing ι R M N} [P.IsCrystallographic] {b : P.Base}
variable [Finite ι] [IsDomain R] [CharZero R]
variable (b)
attribute [local instance 100] LieRing.ofAssociativeRing
variable {b}
variable [DecidableEq ι]
variable [Fintype ι]

theorem lhs_e_lie_v_ne {i j : ι} {k : b.support} (h : P.root j = P.root k + P.root i) :
    ⁅e k, v b i⁆ = (P.chainBotCoeff k i + 1 : R) • v b j := by
  let := P.indexNeg
  ext (l | l)
  · replace h : i ≠ -k := by rintro rfl; exact P.ne_zero j <| by simpa using h
    simp [e, h, -indexNeg_neg]
  · simp [e, ← h, Pi.single_apply]

end RootPairing.GeckConstruction
end
