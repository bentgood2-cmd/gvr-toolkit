import Mathlib.Basic.ENNReal.Operations

set_option doc.verso true
set_option doc.verso.suggestions false
open Set NNReal ENNReal
namespace ENNReal
variable {a b c d : ℝ≥0∞} {r p q : ℝ≥0}
section Mul
end Mul
section OperationsAndOrder
end OperationsAndOrder
section OperationsAndInfty
variable {α : Type*} {n : ℕ}
end OperationsAndInfty
section Cancel
end Cancel
section Sub
end Sub
section Interval
variable {x y : ℝ≥0∞} {ε ε₁ ε₂ : ℝ≥0∞}
end Interval
section iInf
variable {ι : Sort*} {f g : ι → ℝ≥0∞}
variable {a b c d : ℝ≥0∞} {r : ℝ≥0}
variable {κ : Sort*}
end iInf
section iSup
variable {ι κ : Sort*} {f g : ι → ℝ≥0∞} {s : Set ℝ≥0∞} {a : ℝ≥0∞}

theorem lhs_iSup_add_iSup_le [Nonempty ι] [Nonempty κ] {g : κ → ℝ≥0∞} (h : ∀ i j, f i + g j ≤ a) :
    iSup f + iSup g ≤ a := by simp_rw [iSup_add, add_iSup]; exact iSup₂_le h

end iSup
end ENNReal
