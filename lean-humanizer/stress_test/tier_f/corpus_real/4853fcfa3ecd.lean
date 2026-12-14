import Mathlib.Basic.Complex.Basic

open Set Function
namespace Complex
open scoped ComplexConjugate
attribute [local ext] Complex.ext
namespace SMul
end SMul
open scoped Complex.SMul
section SMul
variable {R : Type*} [SMul R ℝ]
end SMul
section computable_shortcuts
end computable_shortcuts
variable {α : Type*}

theorem lhs_normSq_sub (z w : ℂ) : normSq (z - w) = normSq z + normSq w - 2 * (z * conj w).re := by
  rw [sub_eq_add_neg, normSq_add]
  simp only [map_neg, mul_neg, neg_re, normSq_neg]
  ring

end Complex
