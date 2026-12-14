import Mathlib.Algebra.Order.Star.Basic

open Set
open scoped NNRat
variable {R A : Type*}
section prereq
variable [Semiring R] [StarRing R]
  [NonUnitalSemiring A] [StarRing A] [Module R A]
  [StarModule R A] [IsScalarTower R A A] [SMulCommClass R A A]
end prereq
namespace StarOrderedRing
section NonUnitalSemiring
variable [NonUnitalSemiring R] [PartialOrder R] [StarRing R]
variable [StarOrderedRing R] {x y : R}
variable [IsCancelAdd R]
end NonUnitalSemiring
end StarOrderedRing
section NonUnitalSemiring
variable [NonUnitalSemiring R] [PartialOrder R] [StarRing R] [StarOrderedRing R]

theorem lhs_star_right_conjugate_pos {a : R} (ha : 0 < a) {c : R} (hc : IsRegular c) :
    0 < c * a * star c := by
  simpa only [star_star] using star_left_conjugate_pos ha hc.star

end NonUnitalSemiring
