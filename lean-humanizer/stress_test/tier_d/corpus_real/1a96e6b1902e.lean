import Mathlib.Analysis.SpecialFunctions.Trigonometric.Angle

open Real
noncomputable section
namespace Real
namespace Angle

theorem lhs_toReal_injective : Function.Injective toReal := by
  intro θ ψ h
  induction θ using Real.Angle.induction_on
  induction ψ using Real.Angle.induction_on
  simpa [toReal_coe, toIocMod_eq_toIocMod, zsmul_eq_mul, mul_comm _ (2 * π), ←
    angle_eq_iff_two_pi_dvd_sub, eq_comm] using h

end Angle
end Real
end
