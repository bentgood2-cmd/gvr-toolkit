import Mathlib.CategoryTheory.Sites.Equivalence

universe v₁ v₂ v₃ v₄ u₁ u₂ u₃ u₄ w
namespace CategoryTheory
open CategoryTheory.Functor Limits GrothendieckTopology
variable {C : Type u₁} [Category.{v₁} C] (J : GrothendieckTopology C)
variable {D : Type u₂} [Category.{v₂} D] (K : GrothendieckTopology D) (e : C ≌ D) (G : D ⥤ C)
variable (A : Type u₃) [Category.{v₃} A]
namespace Equivalence

theorem lhs_eq_inducedTopology_of_isDenseSubsite [e.inverse.IsDenseSubsite K J] :
    K = e.inverse.inducedTopology J := by
  ext
  rw [mem_inducedTopology_iff_of_isCoverDense]
  exact (e.inverse.functorPushforward_mem_iff K J).symm

end Equivalence
end CategoryTheory
