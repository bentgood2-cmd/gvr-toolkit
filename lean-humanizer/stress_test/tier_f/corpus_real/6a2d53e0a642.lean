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
end Cylinders
section MulSubshiftDef
variable (A : Type*) [TopologicalSpace A]
variable (G : Type*) [Monoid G]
end MulSubshiftDef
section Forbidden
variable {A G : Type*} [Inhabited A] [Monoid G]
end Forbidden
section OccursInAt
variable {A : Type*} [Inhabited A]
variable {G : Type*} [Monoid G] [IsLeftCancelMul G]
namespace Pattern

theorem lhs_mulOccursInAt_mulShift {A G : Type*} [Inhabited A] [Monoid G]
    (p : Pattern A G) (x : G → A) (g h : G) :
    p.mulOccursInAt (mulShift g x) h ↔ p.mulOccursInAt x (g * h) := by
  simp only [Pattern.mulOccursInAt, mulShift_apply, mul_assoc]

end Pattern
end OccursInAt
end FullShift
end SymbolicDynamics
end
