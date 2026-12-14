import Mathlib.Algebra.Order.Floor.Ring

open Set
namespace Mathlib.Meta.Positivity
open Lean.Meta Qq
variable {α : Type*}
end Mathlib.Meta.Positivity
variable {F R S : Type*}
namespace Int
variable [Ring R] [LinearOrder R] [FloorRing R] {z : ℤ} {a b : R}
section floor
variable [IsOrderedAddMonoid R]
section LinearOrderedRing
variable {R : Type*} [Ring R] [LinearOrder R] [IsOrderedAddMonoid R] [FloorRing R] {a b : R}
end LinearOrderedRing
section LinearOrderedField
variable {k : Type*} [Field k] [LinearOrder k] [IsOrderedRing k] [FloorRing k] {a : k}
end LinearOrderedField
end floor
section fract
variable [IsOrderedAddMonoid R]
section LinearOrderedField
variable {k : Type*} [Field k] [LinearOrder k] [IsOrderedRing k] [FloorRing k] {b : k}
end LinearOrderedField
end fract
section ceil
variable [IsOrderedAddMonoid R]
end ceil
section LinearOrderedField
variable {k : Type*} [Field k] [LinearOrder k] [IsOrderedRing k] [FloorRing k] {a b : k}
end LinearOrderedField
end Int
namespace Int
variable [Ring R] [LinearOrder R] [Ring S] [LinearOrder S] [FloorRing R] [FloorRing S]
variable [FunLike F R S] [RingHomClass F R S] {a : R} {b : S}
end Int
namespace Nat
variable [Ring R] [LinearOrder R] [FloorRing R] [IsOrderedAddMonoid R] {a : R}
end Nat
section FloorRingToSemiring
variable [Ring R] [LinearOrder R] [FloorRing R]
variable {a : R}

theorem Int.lhs_natCast_floor_eq_floor (ha : 0 ≤ a) : (⌊a⌋₊ : ℤ) = ⌊a⌋ := by
  rw [← Int.floor_toNat, Int.toNat_of_nonneg (Int.floor_nonneg.2 ha)]

end FloorRingToSemiring
