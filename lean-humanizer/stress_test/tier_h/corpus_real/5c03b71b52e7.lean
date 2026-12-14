import Mathlib.NumberTheory.Real.Irrational

open Rat Real

theorem lhs_exists_rat_of_not_irrational {x : ℝ} (hx : ¬ Irrational x) : ∃ (q : ℚ), x = q := by
  grind [Irrational]

