import Mathlib.Combinatorics.Digraph.Basic

open Function
namespace Digraph
variable {ι : Sort*} {V : Type*} (G : Digraph V) {a b : V}
section Order

theorem lhs_iInf_adj {f : ι → Digraph V} : (⨅ i, f i).Adj a b ↔ (∀ i, (f i).Adj a b) := by simp [iInf]

end Order
end Digraph
