import Mathlib.AlgebraicGeometry.Gluing

noncomputable section
universe v u
open TopologicalSpace CategoryTheory Opposite Topology
open CategoryTheory.Limits AlgebraicGeometry.PresheafedSpace
open CategoryTheory.GlueData
namespace AlgebraicGeometry
namespace Scheme
namespace GlueData
variable (D : GlueData.{u})
local notation "𝖣" => D.toGlueData
local notation "D_" => TopCat.GlueData.toGlueData
  D.toLocallyRingedSpaceGlueData.toSheafedSpaceGlueData.toPresheafedSpaceGlueData.toTopGlueData
end GlueData
namespace Cover
variable {X : Scheme.{u}} (𝒰 : OpenCover.{u} X)

theorem lhs_gluedCoverT_p_snd_snd (x y z : 𝒰.I₀) :
    gluedCoverT' 𝒰 x y z ≫ pullback.snd _ _ ≫ pullback.snd _ _ =
      pullback.fst _ _ ≫ pullback.fst _ _ := by
  delta gluedCoverT'; simp

end Cover
end Scheme
end AlgebraicGeometry
end
