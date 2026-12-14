import Mathlib.Combinatorics.Graph.Connected.EdgeCut

variable {α β : Type*} {G H K : Graph α β} {S S' : Set α} {F F' B : Set β} {e : β} {u v : α}
open Set symmDiff
namespace Graph
section edgeCut

theorem lhs_edgeCut_symmDiff : G.edgeCut (S ∆ S') = G.edgeCut S ∆ G.edgeCut S' := by
  ext e
  wlog he : e ∈ E(G) generalizing
  · grind [IsSubgraph.isLink_iff']
  obtain ⟨x, y, hxy⟩ := exists_isLink_of_mem_edgeSet he
  grind [hxy.mem_edgeCut_iff]

end edgeCut
end Graph
