import Mathlib.Combinatorics.Graph.Basic

variable {α β : Type*} {x y z u v w : α} {e f : β}
open Set
namespace Graph
variable {G H : Graph α β}
variable {vertexSet : Set α} {edgeSet : Set β}

theorem lhs_bouquet_isLoopAt (v : α) (edgeSet : Set β) :
    (bouquet v edgeSet).IsLoopAt e x ↔ e ∈ edgeSet ∧ x = v := by simp

end Graph
