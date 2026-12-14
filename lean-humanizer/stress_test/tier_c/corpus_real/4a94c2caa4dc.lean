import Mathlib.NumberTheory.ModularForms.EisensteinSeries.E2.Defs

open UpperHalfPlane hiding I
open ModularForm EisensteinSeries Matrix.SpecialLinearGroup Filter Complex MatrixGroups
  SummationFilter Real
namespace EisensteinSeries
local notation "φ" => Matrix.SpecialLinearGroup.map (Int.castRingHom ℝ)

theorem lhs_D2_T : D2 ModularGroup.T = 0 := by
  ext z
  simp [D2, ModularGroup.T]

end EisensteinSeries
