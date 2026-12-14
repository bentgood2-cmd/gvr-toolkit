import Mathlib.Combinatorics.SimpleGraph.Subgraph

universe u v
namespace SimpleGraph
variable {ι : Sort*} {V : Type u} {W : Type v}
namespace Subgraph
variable {G : SimpleGraph V} {G' G₁ G₂ : G.Subgraph} {a b : V}
section map
variable {G' : SimpleGraph W} {f : G →g G'}
end map
end Subgraph
section MkProperties
variable {G : SimpleGraph V} {G' : SimpleGraph W}

theorem lhs_subgraphOfAdj_le_of_adj {v w : V} (H : G.Subgraph) (h : H.Adj v w) :
    G.subgraphOfAdj (H.adj_sub h) ≤ H := by
  constructor
  · grind [subgraphOfAdj_verts, h.fst_mem, h.snd_mem]
  · grind [subgraphOfAdj_adj, h.symm]

end MkProperties
end SimpleGraph
