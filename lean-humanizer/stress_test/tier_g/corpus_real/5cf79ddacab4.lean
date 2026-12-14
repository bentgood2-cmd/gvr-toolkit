import Mathlib.RingTheory.Noetherian.Basic

open Set
section
variable {R S M P : Type*}
variable [Semiring R] [Semiring S] [AddCommMonoid M] [AddCommMonoid P]
variable [Module R M] [Module S P]
open IsNoetherian
end
namespace Module
variable {R S M N : Type*}
variable [Semiring R] [Semiring S] [AddCommMonoid M] [AddCommMonoid N] [Module R M] [Module S N]
variable (R M)
variable {R M}
end Module
section
variable {R S M N P : Type*}
variable [Ring R] [Ring S] [AddCommGroup M] [AddCommGroup N] [AddCommGroup P]
variable [Module R M] [Module R N] [Module S P]
open IsNoetherian
variable {ι : Type*} [Finite ι]
end
section CommRing
variable (R M N : Type*) [CommRing R] [AddCommGroup M] [AddCommGroup N] [Module R M] [Module R N]
  [IsNoetherian R M] [Module.Finite R N]
end CommRing
open IsNoetherian Submodule Function
section
variable {R M : Type*} [Semiring R] [AddCommMonoid M] [Module R M]
end
section
variable {R M N P : Type*} [Semiring R] [AddCommMonoid M] [Module R M] [IsNoetherian R M]
variable [AddCommMonoid N] [Module R N] [AddCommMonoid P] [Module R P] [Nontrivial P]
end
namespace Submodule
variable {R M : Type*} [Ring R] [AddCommGroup M] [Module R M]

theorem FG.lhs_of_le [IsNoetherianRing R] {S T : Submodule R M} (hT : T.FG) (hST : S ≤ T) : S.FG := by
  rw [← Module.Finite.iff_fg] at hT
  exact FG.of_le_of_isNoetherian hST

end Submodule
