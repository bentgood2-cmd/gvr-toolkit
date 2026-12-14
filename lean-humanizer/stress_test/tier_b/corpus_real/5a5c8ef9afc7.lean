import Mathlib.Combinatorics.SimpleGraph.Operations

open Finset
namespace SimpleGraph
variable {V : Type*} (G : SimpleGraph V) (s t : V)
section ReplaceVertex
variable [DecidableEq V]
variable {t}
variable {s}
variable [Fintype V] [DecidableRel G.Adj]
end ReplaceVertex
section AddEdge
variable {s t}

theorem lhs_disjoint_edge {u v : V} : Disjoint G (edge u v) ↔ ¬G.Adj u v := by
  rcases eq_or_ne u v with rfl | h
  · simp [edge_self_eq_bot]
  simp [← disjoint_edgeSet, edgeSet_edge_of_ne h]

end AddEdge
end SimpleGraph
