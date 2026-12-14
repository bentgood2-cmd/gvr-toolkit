import Init.Grind.Ring.Basic

namespace Lean.Grind
attribute [local instance] Semiring.natCast Ring.intCast
namespace Semiring
open NatModule
variable {α : Type u} [Semiring α]
end Semiring
namespace Ring
open AddCommMonoid AddCommGroup NatModule IntModule
open Semiring hiding add_assoc add_comm
variable {α : Type u} [Ring α]
end Ring
namespace CommSemiring
open Semiring
variable {α : Type u} [CommSemiring α]
end CommSemiring
open Semiring hiding add_comm add_assoc add_zero
open Ring hiding neg_add_cancel
open CommSemiring CommRing
namespace IsCharP
section
variable (p) [Semiring α] [IsCharP α p]
end
section Semiring
variable (p)
variable [Semiring α] [IsCharP α p]

theorem lhs_natCast_ext {x y : Nat} (h : x % p = y % p) : (x : α) = (y : α) := by
  rw [← ofNat_eq_natCast, ← ofNat_eq_natCast]
  exact ofNat_ext p h

end Semiring
end IsCharP
end Lean.Grind
