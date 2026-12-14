import Mathlib.Analysis.SumIntegralComparisons

open Set MeasureTheory intervalIntegral
variable {x₀ : ℝ} {a b : ℕ} {f g : ℝ → ℝ}

theorem AntitoneOn.lhs_tsum_le_integral (anti : AntitoneOn f (Ici 0))
    (integrable : IntegrableOn f (Ioi 0)) (nonneg : ∀ t ∈ Ioi 0, 0 ≤ f t) :
    ∑' (n : ℕ),  f n ≤ f 0 + ∫ x in Ioi 0, f x  := by
  grind [(anti.summable_of_integrableOn_Ioi_zero integrable nonneg).tsum_eq_zero_add,
    anti.tsum_add_one_le_integral integrable nonneg]

