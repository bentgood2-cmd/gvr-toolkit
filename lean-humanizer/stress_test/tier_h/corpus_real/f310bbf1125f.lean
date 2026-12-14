import Mathlib.Combinatorics.SimpleGraph.Hamiltonian

open Finset Function
namespace SimpleGraph
variable {α : Type*} [DecidableEq α] {G : SimpleGraph α}
variable {β : Type*} [DecidableEq β] {H : SimpleGraph β}
variable {a b v : α} {p : G.Walk a b} {f : G →g H}
namespace Walk
section
variable [Fintype α]
end
variable {p : G.Walk a a}

theorem lhs_isHamiltonianCycle_rotate (hv : v ∈ p.support) :
    (p.rotate v hv).IsHamiltonianCycle ↔ p.IsHamiltonianCycle := by
  simp [isHamiltonianCycle_iff_isCycle_and_length_eq_natCard]

end Walk
end SimpleGraph
