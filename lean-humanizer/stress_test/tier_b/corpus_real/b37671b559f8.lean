import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected

open Function
universe u v w
namespace SimpleGraph
variable {V : Type u} {V' : Type v} {V'' : Type w}
variable (G : SimpleGraph V) (G' : SimpleGraph V') (G'' : SimpleGraph V'')
variable {G}
variable (G)
variable {G G' G''}
namespace ConnectedComponent
variable {φ : G ≃g G'} {v : V} {v' : V'}
end ConnectedComponent
namespace Iso
end Iso
namespace ConnectedComponent
end ConnectedComponent
section BridgeEdges
variable {u v : V} {e : Sym2 V}

theorem Reachable.lhs_reachable_deleteEdges_of_not_isBridge (he : ¬G.IsBridge e) (h : G.Reachable u v) :
    (G.deleteEdges {e}).Reachable u v := by
  have ⟨p⟩ := h
  induction p with | nil => simp | @cons u v w hadj p ih
  refine .trans ?_ <| ih ⟨p⟩
  rcases eq_or_ne s(u, v) e with rfl | hne
  · exact isBridge_iff.not_left.mp he
  · exact deleteEdges_adj.mpr ⟨hadj, hne⟩ |>.reachable

end BridgeEdges
end SimpleGraph
