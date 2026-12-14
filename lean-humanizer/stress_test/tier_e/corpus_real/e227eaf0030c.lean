import Mathlib.Basic.NNReal.Basic

open Function Set
open scoped BigOperators
namespace NNReal
variable {M : Type*} [Zero M]
variable {ι : Type*} {s : Finset ι} {f : ι → ℝ}
section Set
end Set
open Real
section Sub
end Sub
section Csupr
open Set
variable {ι : Sort*} {f : ι → ℝ≥0}
variable [Nonempty ι]

theorem lhs_le_iInf_mul {a : ℝ≥0} {g : ι → ℝ≥0} {h : ℝ≥0} (H : ∀ i, a ≤ g i * h) : a ≤ iInf g * h := by
  rw [iInf_mul]
  exact le_ciInf H

end Csupr
end NNReal
