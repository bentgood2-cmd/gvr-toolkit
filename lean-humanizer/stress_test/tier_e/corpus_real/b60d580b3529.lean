import Mathlib.Data.List.Rotate

universe u
variable {α : Type u}
open Nat Function
namespace List
section IsRotated
variable (l l' : List α)
variable {l l'} {a : α}

theorem IsRotated.lhs_cons_append_singleton : a :: l ~r l ++ [a] := by
  simpa using isRotated_append (l := [a])

end IsRotated
end List
