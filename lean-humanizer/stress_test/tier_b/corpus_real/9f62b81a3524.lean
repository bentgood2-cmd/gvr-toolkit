import Mathlib.Algebra.Category.MonCat.FilteredColimits

universe v u
noncomputable section
open CategoryTheory Limits
open IsFiltered renaming max → max' -- avoid name collision with `_root_.max`.
namespace MonCat.FilteredColimits
section
variable {J : Type v} [SmallCategory J] (F : J ⥤ MonCat.{max v u})
variable [IsFiltered J]

theorem lhs_colimit_mul_mk_eq_p {j : J} (x y : F.obj j) :
    M.mk.{v, u} F ⟨j, x⟩ * M.mk.{v, u} F ⟨j, y⟩ = M.mk.{v, u} F ⟨j, x * y⟩ := by
  simpa using! colimit_mul_mk_eq F ⟨j, x⟩ ⟨j, y⟩ j (𝟙 _) (𝟙 _)

end
end MonCat.FilteredColimits
end
