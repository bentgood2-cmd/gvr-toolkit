import Mathlib.CategoryTheory.Sites.Hypercover.Zero

set_option doc.verso true
set_option doc.verso.suggestions false
universe w'' w' w v u
namespace CategoryTheory
open Category Limits
variable {C : Type u} [Category.{v} C]
namespace PreZeroHypercover
variable {S T : C} (E : PreZeroHypercover.{w} S) (F : PreZeroHypercover.{w'} S)
section Category
variable {E : PreZeroHypercover.{w} S} {F : PreZeroHypercover.{w'} S}
variable {G : PreZeroHypercover S}
end Category
section Functoriality
variable {D : Type*} [Category* D] {F : C ⥤ D}

theorem lhs_sieve₀_map : (E.map F).sieve₀ = E.sieve₀.functorPushforward F := by
  simp [← Sieve.generate_map_eq_functorPushforward, Presieve.map_ofArrows, map]

end Functoriality
end PreZeroHypercover
end CategoryTheory
