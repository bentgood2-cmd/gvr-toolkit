import Mathlib.Combinatorics.SimpleGraph.Connectivity.EdgeConnectivity

namespace SimpleGraph
variable {V : Type*} {G H : SimpleGraph V} {k l : ℕ∞} {u v w x y : V}

theorem IsEdgeReachable.lhs_zero : G.IsEdgeReachable 0 u v := by simp [IsEdgeReachable]

end SimpleGraph
