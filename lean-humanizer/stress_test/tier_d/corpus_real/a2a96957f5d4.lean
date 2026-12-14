import Mathlib.Combinatorics.SimpleGraph.Metric

namespace SimpleGraph
variable {V W : Type*} (G : SimpleGraph V)
section edist
variable {G} {H : SimpleGraph W} {u v w : V}
end edist
section dist
variable {G} {H : SimpleGraph W} {u v w : V}

theorem Reachable.lhs_dist_triangle_right (h : G.Reachable v w) (u) :
    G.dist u w ≤ G.dist u v + G.dist v w := by
  by_cases! h' : ¬G.Reachable u w
  · grind [dist_eq_zero_iff_eq_or_not_reachable]
  rw [← ENat.natCast_le_natCast, ENat.natCast_add]
  grind [SimpleGraph.edist_triangle, Reachable.trans, Reachable.symm]

end dist
end SimpleGraph
