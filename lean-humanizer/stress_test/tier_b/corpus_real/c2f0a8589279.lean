import Mathlib.Combinatorics.SimpleGraph.Walk.Maps

namespace SimpleGraph
namespace Walk
universe u v w
variable {V : Type u} {V' : Type v} {V'' : Type w}
variable {G : SimpleGraph V} {G' : SimpleGraph V'} {G'' : SimpleGraph V''}
variable (f : G →g G') (f' : G' →g G'') {u v u' v' w : V} (p : G.Walk u v)

theorem lhs_getVert_map (n : ℕ) : (p.map f).getVert n = f (p.getVert n) := by
  induction p generalizing n <;> cases n <;> simp [*]

end Walk
end SimpleGraph
