import Mathlib.Algebra.Star.Orthogonal

open scoped Function StarRing
open Finset
section NonUnitalSemiring
variable {R : Type*} [NonUnitalSemiring R] [StarRing R] {p q : R}
namespace IsStarOrtho

theorem lhs_add_mul_star_add (h : p ⋆⟂ q) :
    (p + q) * star (p + q) = p * star p + q * star q := by
  simpa using h.star.star_add_mul_add

end IsStarOrtho
end NonUnitalSemiring
