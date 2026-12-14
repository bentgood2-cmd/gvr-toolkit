import Mathlib.CategoryTheory.Sites.Coherent.RegularSheaves

namespace CategoryTheory
open Limits
variable {C D E : Type*} [Category* C] [Category* D] [Category* E]
open Opposite Presieve CategoryTheory.Functor
namespace regularTopology

theorem lhs_equalizerCondition_iff_isSheaf (F : Cᵒᵖ ⥤ D) [Preregular C]
    [∀ {Y X : C} (f : Y ⟶ X) [EffectiveEpi f], HasPullback f f] :
    EqualizerCondition F ↔ Presheaf.IsSheaf (regularTopology C) F := by
  dsimp [regularTopology]
  rw [Presheaf.isSheaf_iff_isLimit_coverage]
  constructor
  · rintro hF X _ ⟨Y, f, rfl, _⟩
    exact (equalizerConditionMap_iff_nonempty_isLimit F f).1 (hF f)
  · intro hF Y X f _
    exact (equalizerConditionMap_iff_nonempty_isLimit F f).2 (hF _ ⟨_, f, rfl, inferInstance⟩)

end regularTopology
end CategoryTheory
