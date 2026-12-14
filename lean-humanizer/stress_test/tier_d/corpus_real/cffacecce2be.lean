import Mathlib.AlgebraicGeometry.RelativeGluing

universe u
open CategoryTheory Limits
namespace AlgebraicGeometry
namespace Scheme.Cover
variable {S : Scheme.{u}} (𝒰 : S.OpenCover) [Category 𝒰.I₀] [𝒰.LocallyDirected]
variable {𝒰} (d : RelativeGluingData 𝒰)
namespace RelativeGluingData
variable [Small.{u} 𝒰.I₀] [Quiver.IsThin 𝒰.I₀]

theorem lhs_ι_toBase (i : 𝒰.I₀) :
    colimit.ι d.functor i ≫ d.toBase = d.natTrans.app i ≫ 𝒰.f i := by
  simp [toBase]

end RelativeGluingData
end Scheme.Cover
end AlgebraicGeometry
