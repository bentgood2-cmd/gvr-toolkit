import Mathlib.CategoryTheory.Abelian.SerreClass.Basic

universe v v' u u'
namespace CategoryTheory
open Limits ZeroObject
variable {C : Type u} [Category.{v} C] [Abelian C] (P : ObjectProperty C)
  {D : Type u'} [Category.{v'} D] [Abelian D]
namespace ObjectProperty
variable [P.IsSerreClass]

theorem lhs_prop_X₂_of_exact {S : ShortComplex C} (hS : S.Exact)
    (h₁ : P S.X₁) (h₃ : P S.X₃) : P S.X₂ := by
  let d := S.homologyData
  have := hS.epi_f' d.left
  have := hS.mono_g' d.right
  exact (P.prop_X₂_of_shortExact (hS.shortExact d)
    (P.prop_of_epi d.left.f' h₁) (P.prop_of_mono d.right.g' h₃) :)

end ObjectProperty
end CategoryTheory
