import Mathlib.Data.Fin.Basic

open Fin Nat Function
namespace Fin
variable {n m : ℕ}
section coe
end coe
section Order
end Order
open Int
section Add
section Monoid
end Monoid
section OfNatCoe
open Fin.NatCast

theorem lhs_natCast_eq_last (n) : (n : Fin (n + 1)) = Fin.last n := by ext; simp

end OfNatCoe
end Add
end Fin
