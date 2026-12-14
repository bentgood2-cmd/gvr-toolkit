import Mathlib.Analysis.SpecialFunctions.Complex.Circle

open Complex Function Set
open Real
namespace Circle
variable {x y : Circle}
end Circle
namespace Real.Angle

theorem lhs_arg_toCircle (θ : Angle) : (arg θ.toCircle : Angle) = θ := by
  induction θ using Angle.induction_on
  rw [toCircle_coe, Circle.coe_exp, exp_mul_I, ← ofReal_cos, ← ofReal_sin, ←
    Angle.cos_coe, ← Angle.sin_coe, arg_cos_add_sin_mul_I_coe_angle]

end Real.Angle
