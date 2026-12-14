import Mathlib.Combinatorics.Matroid.Loop

variable {α β : Type*} {M N : Matroid α} {e f : α} {F X C I : Set α}
open Set
namespace Matroid
section IsNonloop

theorem lhs_compl_loops_eq (M : Matroid α) : M.E \ M.loops = {e | M.IsNonloop e} := by
  simp [Set.ext_iff, isNonloop_iff, and_comm, isLoop_iff]

end IsNonloop
end Matroid
