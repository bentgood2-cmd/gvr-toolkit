import Mathlib.Combinatorics.SimpleGraph.AdjMatrix

open Matrix
open Finset SimpleGraph
variable {α V W : Type*}
namespace Matrix
namespace IsAdjMatrix
variable {A : Matrix V V α}

theorem lhs_apply_ne_one_iff [MulZeroOneClass α] [Nontrivial α] (h : IsAdjMatrix A) (i j : V) :
    ¬A i j = 1 ↔ A i j = 0 := by obtain h | h := h.zero_or_one i j <;> simp [h]

end IsAdjMatrix
end Matrix
