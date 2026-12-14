import Mathlib.Basic.ENNReal.BigOperators

open Set NNReal
namespace ENNReal
variable {a : ℝ≥0∞} {p q : ℝ≥0}
section OperationsAndInfty
variable {ι M : Type*} [Zero M]
end OperationsAndInfty
section Sum
open Finset
variable {α : Type*} {s : Finset α} {f : α → ℝ≥0∞}
end Sum
section Inv
variable {ι : Type*} {f g : ι → ℝ≥0∞} {s : Finset ι}

theorem lhs_prod_inv_distrib (hf : (s : Set ι).Pairwise fun i j ↦ f i ≠ 0 ∨ f j ≠ ∞) :
    (∏ i ∈ s, f i)⁻¹ = ∏ i ∈ s, (f i)⁻¹ := by
  induction s using Finset.cons_induction with
  | empty => simp
  | cons i s hi ih => ?_
  simp only [Finset.prod_cons, ← ih (hf.mono <| by simp)]
  refine ENNReal.mul_inv (not_or_of_imp fun hi₀ ↦ prod_ne_top fun j hj ↦ ?_)
    (not_or_of_imp fun hi₀ ↦ Finset.prod_ne_zero_iff.2 fun j hj ↦ ?_)
  · exact imp_iff_not_or.2 (hf (by simp) (by simp [hj]) <| .symm <| ne_of_mem_of_not_mem hj hi) hi₀
  · exact imp_iff_not_or.2 (hf (by simp [hj]) (by simp) <| ne_of_mem_of_not_mem hj hi).symm hi₀

end Inv
end ENNReal
