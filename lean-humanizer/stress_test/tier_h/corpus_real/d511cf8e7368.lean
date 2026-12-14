import Mathlib.Data.List.Permutation

open Nat Function
variable {α β : Type*}
namespace List

theorem lhs_map_permutationsAux2 (t : α) (ts : List α) (ys : List α) (f : List α → β) :
    (permutationsAux2 t ts [] ys id).2.map f = (permutationsAux2 t ts [] ys f).2 := by
  rw [map_permutationsAux2' id, map_id, map_id]
  · rfl
  simp

end List
