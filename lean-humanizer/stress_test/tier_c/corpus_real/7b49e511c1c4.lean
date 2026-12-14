import Mathlib.CategoryTheory.Limits.Types.Coproducts

universe w v u
namespace CategoryTheory
namespace Limits
variable {C : Type u} (F : C → Type v)
variable {F}
namespace CofanTypes
section
variable {c : CofanTypes.{w} F} (hc : Functor.CoconeTypes.IsColimit c)
end
end CofanTypes
namespace Cofan
variable {C : Type u} {F : C → Type v} (c : Cofan F)

theorem lhs_nonempty_isColimit_iff_bijective_fromSigma :
    Nonempty (IsColimit c) ↔ Function.Bijective c.cofanTypes.fromSigma := by
  rw [← isColimit_cofanTypes_iff, CofanTypes.isColimit_iff_bijective_fromSigma]

end Cofan
end Limits
end CategoryTheory
