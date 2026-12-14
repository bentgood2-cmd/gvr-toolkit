import Mathlib.Data.Int.WithZero

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
open scoped NNReal
open Multiplicative WithZero
namespace WithZeroMulInt

theorem lhs_toNNReal_strictMono {e : ℝ≥0} (he : 1 < e) :
    StrictMono (toNNReal he.ne_zero) := by
  intro x y
  cases y
  · simp
  cases x
  · simpa using! zpow_pos he.pos _
  · simp [toNNReal, he]

end WithZeroMulInt
end
