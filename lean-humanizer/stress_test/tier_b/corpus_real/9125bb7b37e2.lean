import Mathlib.RingTheory.Polynomial.Content

namespace Polynomial
section Primitive
variable {R : Type*} [CommSemiring R]
end Primitive
variable {R : Type*} [CommRing R]
section NormalizedGCDMonoid
variable [NormalizedGCDMonoid R]
section PrimPart
end PrimPart

theorem IsPrimitive.lhs_mul {p q : R[X]} (hp : p.IsPrimitive) (hq : q.IsPrimitive) :
    (p * q).IsPrimitive := by
  rw [isPrimitive_iff_content_eq_one, ← normalize_content, normalize_eq_one]
  refine (associated_content_mul p q).symm.isUnit ?_
  simp_rw [hp.content_eq_one, hq.content_eq_one, mul_one, isUnit_one]

end NormalizedGCDMonoid
end Polynomial
