import Mathlib.Topology.Sheaves.Alexandrov

noncomputable section
universe v u
open CategoryTheory Limits Functor
open TopCat Presheaf SheafCondition
open TopologicalSpace Topology
variable
  {X : Type v} [TopologicalSpace X] [Preorder X] [Topology.IsUpperSet X]
  {C : Type u} [Category.{v} C] [HasLimits C]
  (F : X ⥤ C)
namespace Alexandrov

theorem lhs_principalOpen_le_iff {x : X} (U : Opens X) :
    principalOpen x ≤ U ↔ x ∈ U := by
  refine ⟨fun h => h <| self_mem_principalOpen _, fun hx y hy => ?_⟩
  have := U.isOpen
  rw [IsUpperSet.isOpen_iff_isUpperSet] at this
  exact this hy hx

end Alexandrov
end
