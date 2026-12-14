import Mathlib.Dynamics.SymbolicDynamics.Basic

noncomputable section
open Set
namespace SymbolicDynamics
namespace FullShift
section ShiftDefinition
variable {A G : Type*} [Monoid G]
variable [TopologicalSpace A]
end ShiftDefinition
section Cylinders
variable {A G : Type*}
variable [TopologicalSpace A]

theorem lhs_isOpen_cylinder [DiscreteTopology A] (U : Finset G) (x : G → A) :
    IsOpen (cylinder U x) := by
  simpa [cylinder_eq_set_pi U x] using isOpen_set_pi (U.finite_toSet) (by simp)

end Cylinders
end FullShift
end SymbolicDynamics
end
