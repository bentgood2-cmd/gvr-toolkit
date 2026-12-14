import Mathlib.Combinatorics.SimpleGraph.Trails

namespace SimpleGraph
variable {V : Type*} {G : SimpleGraph V} {u v w : V} {p : G.Walk u v}
namespace Walk
variable [DecidableEq V]

theorem lhs_isEulerian_of_bot (p : Walk ⊥ u v) : p.IsEulerian := by
  intro e h
  simp at h

end Walk
end SimpleGraph
