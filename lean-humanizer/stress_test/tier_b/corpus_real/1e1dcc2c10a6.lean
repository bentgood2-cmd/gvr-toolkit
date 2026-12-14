import Mathlib.Combinatorics.SimpleGraph.Sum

namespace SimpleGraph
variable {U U' V V' W W' γ : Type*} {G : SimpleGraph V} {H : SimpleGraph W} {I : SimpleGraph U}
  {G' : SimpleGraph V'} {H' : SimpleGraph W'} {I' : SimpleGraph U'} {v v' : V} {w w' : W}

theorem lhs_map_inr : G.map .inr = (⊥ : SimpleGraph W) ⊕g G := by
  grind

end SimpleGraph
