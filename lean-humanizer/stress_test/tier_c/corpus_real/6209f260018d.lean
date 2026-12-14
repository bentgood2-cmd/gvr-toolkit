import Mathlib.Combinatorics.Matroid.Constructions

variable {α : Type*} {M : Matroid α} {E B I X R J : Set α}
namespace Matroid
open Set
section EmptyOn
end EmptyOn
section LoopyOn

theorem lhs_loopyOn_isBase_iff : (loopyOn E).IsBase B ↔ B = ∅ := by
  simp [Maximal, isBase_iff_maximal_indep]

end LoopyOn
end Matroid
