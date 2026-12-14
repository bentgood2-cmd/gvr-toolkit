import Mathlib.Algebra.GCDMonoid.Multiset

namespace Multiset
variable {α : Type*} [CommMonoidWithZero α] [NormalizedGCDMonoid α]
section lcm
variable [DecidableEq α]
end lcm
section gcd

theorem lhs_associated_gcd_map_mul (a : α) (s : Multiset α) :
    Associated (s.map (a * ·)).gcd (a * s.gcd) := by
  refine s.induction_on ?_ fun b s ih ↦ ?_
  · simp_rw [map_zero, gcd_zero, mul_zero, Associated.of_eq]
  · simp_rw [map_cons, gcd_cons]
    exact .trans (.gcd .rfl ih) (gcd_mul_left' ..)

end gcd
end Multiset
