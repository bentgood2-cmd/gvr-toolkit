import Mathlib.Data.List.Rotate

universe u
variable {α : Type u}
open Nat Function
namespace List
section IsRotated
variable (l l' : List α)
variable {l l'} {a : α}

theorem lhs_head_cyclicPermutations (l : List α) :
    (cyclicPermutations l).head (cyclicPermutations_ne_nil l) = l := by
  have h : 0 < length (cyclicPermutations l) := length_pos_of_ne_nil (cyclicPermutations_ne_nil _)
  rw [← get_mk_zero h, get_cyclicPermutations, Fin.val_mk, rotate_zero]

end IsRotated
end List
