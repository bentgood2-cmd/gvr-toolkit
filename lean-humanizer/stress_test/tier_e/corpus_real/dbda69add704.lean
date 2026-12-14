import Mathlib.LinearAlgebra.RootSystem.RootPositive

noncomputable section
open FaithfulSMul Function Set Submodule
variable {ι R S M N : Type*} [CommRing S] [LinearOrder S]
  [CommRing R] [Algebra S R]
  [AddCommGroup M] [Module R M] [AddCommGroup N] [Module R N]
namespace RootPairing
namespace InvariantForm
variable {P : RootPairing ι R M N} (B : P.InvariantForm) (i j : ι)

theorem lhs_pairing_mul_eq_pairing_mul_swap :
    P.pairing j i * B.form (P.root i) (P.root i) =
    P.pairing i j * B.form (P.root j) (P.root j) := by
  rw [← B.two_mul_apply_root_root i j, ← B.two_mul_apply_root_root j i, ← B.symm.eq,
    RingHom.id_apply]

end InvariantForm
end RootPairing
end
