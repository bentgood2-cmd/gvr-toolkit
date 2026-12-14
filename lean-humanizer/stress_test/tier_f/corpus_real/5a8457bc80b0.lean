import Mathlib.Combinatorics.SimpleGraph.Connectivity.Represents

universe u
variable {V : Type u}
variable {G : SimpleGraph V}
namespace SimpleGraph.ConnectedComponent
namespace Represents
variable {C : Set G.ConnectedComponent} {s : Set V} {c : G.ConnectedComponent}

theorem lhs_ncard_sdiff_of_notMem (hrep : Represents s C) (h : c ∉ C) :
    (c.supp \ s).ncard = c.supp.ncard := by
  rw [(disjoint_supp_of_notMem hrep h).sdiff_eq_right]

end Represents
end SimpleGraph.ConnectedComponent
