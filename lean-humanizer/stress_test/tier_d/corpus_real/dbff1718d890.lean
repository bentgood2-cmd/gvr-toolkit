import Mathlib.Combinatorics.SimpleGraph.Walk.Chord

namespace SimpleGraph
namespace Walk
variable {V : Type*} {G : SimpleGraph V} {u v w : V}

theorem lhs_isChordless_iff_forall_mem_edges {p : G.Walk u v} :
    p.IsChordless ↔
      ∀ ⦃u' v' : V⦄, u' ∈ p.support → v' ∈ p.support → G.Adj u' v' → s(u', v') ∈ p.edges := by
  simp [IsChordless, Sym2.forall, isChord_sym2Mk]; grind

end Walk
end SimpleGraph
