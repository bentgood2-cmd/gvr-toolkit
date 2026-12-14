import Mathlib.Combinatorics.SimpleGraph.Basic

open Finset Function
universe u v w
namespace SimpleGraph
variable {ι : Sort*} {V : Type u} (G H : SimpleGraph V) {a b c u v w : V} {e : Sym2 V}
section Order

theorem lhs_iSup_adj {f : ι → SimpleGraph V} : (⨆ i, f i).Adj a b ↔ ∃ i, (f i).Adj a b := by simp [iSup]

end Order
end SimpleGraph
