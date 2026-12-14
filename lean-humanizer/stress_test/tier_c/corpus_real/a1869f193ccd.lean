import Mathlib.RingTheory.Localization.Ideal

namespace IsLocalization
section CommSemiring
variable {R : Type*} [CommSemiring R] (M : Submonoid R) (S : Type*) [CommSemiring S]
variable [Algebra R S] [IsLocalization M S]

theorem _root_.Ideal.lhs_localized_p_eq_map (S : Type*) {R : Type*} [CommSemiring R] [CommSemiring S]
    [Algebra R S] (p : Submonoid R) [IsLocalization p S] (I : Ideal R) :
    Submodule.localized' S p (Algebra.linearMap R S) I = I.map (algebraMap R S) := by
  rw [Ideal.map, Ideal.span, Submodule.localized'_eq_span, Algebra.coe_linearMap]

end CommSemiring
end IsLocalization
