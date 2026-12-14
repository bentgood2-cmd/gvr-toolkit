import Mathlib.Combinatorics.SimpleGraph.Copy

open Finset Function
open Fintype (card)
namespace SimpleGraph
variable {V W X : Type*} {G G₁ G₂ G₃ : SimpleGraph V} {H : SimpleGraph W} {I : SimpleGraph X}
section Copy
namespace Copy
end Copy
end Copy
section IsContained
end IsContained
section Free
end Free
section LabelledCopyCount
variable [Fintype V] [Fintype W]
end LabelledCopyCount
section CopyCount
variable [Fintype V]

theorem lhs_copyCount_of_isEmpty [IsEmpty W] (G : SimpleGraph V) (H : SimpleGraph W) :
    G.copyCount H = 1 := by
  cases nonempty_fintype W
  exact (copyCount_le_labelledCopyCount.trans_eq <| labelledCopyCount_of_isEmpty ..).antisymm <|
    copyCount_pos.2 .of_isEmpty

end CopyCount
end SimpleGraph
