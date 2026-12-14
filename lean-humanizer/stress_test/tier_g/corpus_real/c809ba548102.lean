import Mathlib.NumberTheory.ModularForms.EisensteinSeries.E2.Transform

open UpperHalfPlane hiding I
open ModularForm ModularGroup Filter Complex Set SummationFilter
open scoped MatrixGroups
open scoped Real Topology
noncomputable section
namespace EisensteinSeries
section transform

theorem lhs_G2_T_transform : G2 ∣[(2 : ℤ)] T = G2 := by
  ext z
  simp [SL_slash_def, modular_T_smul z, G2_eq_tsum_cexp, denom_apply,
    ← exp_periodic.nat_mul 1 (2 * π * I * z)]
  grind

end transform
end EisensteinSeries
end
