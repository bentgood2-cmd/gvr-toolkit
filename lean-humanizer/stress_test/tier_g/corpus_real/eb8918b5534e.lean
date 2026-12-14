import Mathlib.RingTheory.AdicCompletion.Basic

open Submodule Ideal Quotient
variable {R S T : Type*} [CommRing R] (I : Ideal R)
variable (M : Type*) [AddCommGroup M] [Module R M]
variable {N : Type*} [AddCommGroup N] [Module R N]
variable {I M}
variable (I M)
namespace IsHausdorff
variable {I M}
end IsHausdorff
namespace Hausdorffification
variable {I M}
variable (I M)
variable {M} [h : IsHausdorff I N]
end Hausdorffification
namespace IsPrecomplete
end IsPrecomplete
namespace AdicCompletion
variable {I M}
variable (I M)
variable {I M}
variable (I M)
variable {I M}
variable (I M)
namespace AdicCauchySequence
variable {I M}
end AdicCauchySequence
variable {M}
section Bijective
variable {I}
variable (I M)
variable [IsAdicComplete I M]
variable {M}
end Bijective
end AdicCompletion
namespace IsAdicComplete
open AdicCompletion
section lift
variable [IsAdicComplete I N]
variable {M}

theorem lhs_mkQ_comp_lift {f : (n : ℕ) → M →ₗ[R] N ⧸ (I ^ n • ⊤)}
    (h : ∀ {m n : ℕ} (hle : m ≤ n), factorPow I N hle ∘ₗ f n = f m) (n : ℕ) :
    mkQ (I ^ n • ⊤ : Submodule R N) ∘ₗ lift I f h = f n := by
  ext; simp

end lift
end IsAdicComplete
