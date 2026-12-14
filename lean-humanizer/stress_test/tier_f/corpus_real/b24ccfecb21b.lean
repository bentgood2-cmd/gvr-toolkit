import Mathlib.Combinatorics.SimpleGraph.Matching

open Function
namespace SimpleGraph
variable {V W : Type*} {G G' : SimpleGraph V} {M M' : Subgraph G} {u v w : V}
namespace Subgraph
end Subgraph
namespace ConnectedComponent
section Finite
end Finite
end ConnectedComponent

theorem Walk.IsCycle.lhs_isCycles_spanningCoe_toSubgraph {u : V} {p : G.Walk u u} (hpc : p.IsCycle) :
    p.toSubgraph.spanningCoe.IsCycles := by
  intro v hv
  apply hpc.ncard_neighborSet_toSubgraph_eq_two
  obtain ⟨_, hw⟩ := hv
  exact p.mem_verts_toSubgraph.mp <| p.toSubgraph.edge_vert hw

end SimpleGraph
