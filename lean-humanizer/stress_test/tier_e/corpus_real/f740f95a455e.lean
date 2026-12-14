import Mathlib.Combinatorics.Enumerative.Composition

open List
variable {n : ℕ}
namespace Composition
variable (c : Composition n)

theorem lhs_sizeUpTo_succ {i : ℕ} (h : i < c.length) :
    c.sizeUpTo (i + 1) = c.sizeUpTo i + c.blocks[i] := by
  simp only [sizeUpTo]
  rw [sum_take_succ _ _ h]

end Composition
