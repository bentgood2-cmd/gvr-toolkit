import Mathlib.Combinatorics.SimpleGraph.Paths

open Function
universe u v w
namespace SimpleGraph
variable {V : Type u} {V' : Type v}
variable (G : SimpleGraph V) (G' : SimpleGraph V')
namespace Walk
variable {G G'} {u u' v w : V} {p : G.Walk u v} {f : G →g G'}

theorem IsCycle.lhs_isPath_take {u n} {p : G.Walk u u} (h : p.IsCycle) (hn : n < p.length) :
    (p.take n).IsPath := by
  have : ((p.take (p.length - 1)).take n).IsPath := h.isPath_dropLast.take n
  rwa [take_take, isPath_copy, Nat.min_eq_right <| by lia] at this

end Walk
end SimpleGraph
