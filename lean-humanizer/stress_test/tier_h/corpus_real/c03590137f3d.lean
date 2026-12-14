import Mathlib.Data.List.Permutation

open Nat Function
variable {α β : Type*}
namespace List

theorem lhs_permutationsAux2_snd_eq (t : α) (ts : List α) (r : List β) (ys : List α) (f : List α → β) :
    (permutationsAux2 t ts r ys f).2 =
      ((permutationsAux2 t [] [] ys id).2.map fun x => f (x ++ ts)) ++ r := by
  rw [← permutationsAux2_append, map_permutationsAux2, permutationsAux2_comp_append]

end List
