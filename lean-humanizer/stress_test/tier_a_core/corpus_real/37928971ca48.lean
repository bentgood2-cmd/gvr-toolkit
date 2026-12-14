import Init.Data.Rat.Lemmas

namespace Rat

theorem lhs_inv_zero : (0 : Rat)⁻¹ = 0 := by
  change Rat.inv 0 = 0; unfold Rat.inv; rfl

end Rat
