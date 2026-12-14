import Mathlib.Combinatorics.SimpleGraph.Walk.Basic

namespace SimpleGraph
universe u
variable {V : Type u} (G : SimpleGraph V) {u v w : V}
namespace Walk
variable {G}

theorem lhs_end_mem_tail_support_of_ne {u v : V} (h : u ≠ v) (p : G.Walk u v) : v ∈ p.support.tail := by
  obtain ⟨_, _, _, rfl⟩ := exists_eq_cons_of_ne h p
  simp

end Walk
end SimpleGraph
