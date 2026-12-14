import Mathlib.LinearAlgebra.Matrix.GeneralLinearGroup.Projective

open scoped MatrixGroups
namespace Matrix
namespace ProjGenLinGroup
variable {n R : Type*} [Fintype n] [DecidableEq n] [CommRing R]
end ProjGenLinGroup
section isoPSL
variable {n R : Type*} [Fintype n] [DecidableEq n] [CommRing R]
open Matrix.ProjGenLinGroup
namespace SpecialLinearGroup
end SpecialLinearGroup
namespace ProjectiveSpecialLinearGroup
open Matrix.SpecialLinearGroup
end ProjectiveSpecialLinearGroup
end isoPSL
namespace ProjGenLinGroup
variable {n R : Type*} [Fintype n] [DecidableEq n] [CommRing R] {M : Type*} [Monoid M]
variable [Fact (Even (Fintype.card n))] [LinearOrder R] [IsStrictOrderedRing R]

theorem lhs_signDet_mk (g : GL n R) : signDet (mk g) = Units.map signHom.toMonoidHom g.det := by
  rfl

end ProjGenLinGroup
end Matrix
