import Mathlib.AlgebraicTopology.Quasicategory.InnerFibration

open CategoryTheory MorphismProperty Limits
open scoped Simplicial
universe u
namespace SSet

theorem lhs_horn_ι_mem_innerHornInclusions {n : ℕ} {i : Fin (n + 1)}
    (h0 : 0 < i) (hn : i < Fin.last n) : innerHornInclusions (horn.{u} n i).ι := by
  obtain _ | _ | k := n
  · grind
  · grind
  · exact ⟨i, h0, hn⟩

end SSet
