import Mathlib.Combinatorics.SimpleGraph.Walk.Operations

open Function
namespace SimpleGraph
namespace Walk
universe u
variable {V : Type u} {G : SimpleGraph V} {u v w : V}

theorem lhs_copy_nil {u u'} (hu : u = u') : (Walk.nil : G.Walk u u).copy hu hu = nil := by
  subst_vars
  rfl

end Walk
end SimpleGraph
