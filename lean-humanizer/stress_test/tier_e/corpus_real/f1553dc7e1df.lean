import Mathlib.Combinatorics.SimpleGraph.Finite

open Finset Function
namespace SimpleGraph
variable {V : Type*} (G H : SimpleGraph V) {e : Sym2 V}
section EdgeFinset
variable {G₁ G₂ : SimpleGraph V} [Fintype G.edgeSet] [Fintype G₁.edgeSet] [Fintype G₂.edgeSet]
variable {G}
variable [Fintype V]
end EdgeFinset
section FiniteAt
variable (v) [Fintype (G.neighborSet v)]
section
variable [Fintype (G.incidenceSet v)]
end
variable {G v}
end FiniteAt
section LocallyFinite
variable [LocallyFinite G]
variable {G}
end LocallyFinite
section Finite
variable [Fintype V]

theorem lhs_minDegree_le_maxDegree [DecidableRel G.Adj] : G.minDegree ≤ G.maxDegree := by
  by_cases! he : IsEmpty V
  · simp
  · exact he.elim fun v ↦ (minDegree_le_degree _ v).trans (degree_le_maxDegree _ v)

end Finite
end SimpleGraph
