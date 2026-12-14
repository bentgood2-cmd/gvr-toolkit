import Mathlib.Algebra.ContinuedFractions.Computation.TerminatesIffRat

namespace GenContFract
open GenContFract (of)
variable {K : Type*} [Field K] [LinearOrder K] [FloorRing K]
attribute [local simp] Pair.map IntFractPair.mapFr
section RatOfTerminates
variable (v : K) (n : ℕ)
variable {v}
end RatOfTerminates
section RatTranslation
variable [IsStrictOrderedRing K] {v : K} {q : ℚ}
namespace IntFractPair
end IntFractPair

theorem lhs_coe_of_rat_eq (v_eq_q : v = (↑q : K)) :
    (⟨(of q).h, (of q).s.map (Pair.map (↑))⟩ : GenContFract K) = of v := by
  rcases gcf_v_eq : of v with ⟨h, s⟩; subst v
  obtain rfl : ↑⌊(q : K)⌋ = h := by injection gcf_v_eq
  simp [coe_of_s_rat_eq rfl, gcf_v_eq]

end RatTranslation
end GenContFract
