import Mathlib.CategoryTheory.Galois.Topology

open Topology
universe u₁ u₂ v₁ v₂ v w
namespace CategoryTheory
namespace PreGaloisCategory
open CategoryTheory.Functor
variable {C : Type u₁} [Category.{u₂} C] (F : C ⥤ FintypeCat.{w})

theorem lhs_autEmbedding_range_isClosed : IsClosed (Set.range (autEmbedding F)) := by
  rw [autEmbedding_range]
  exact isClosed_iInter (fun f ↦ isClosed_eq (by fun_prop) (by fun_prop))

end PreGaloisCategory
end CategoryTheory
