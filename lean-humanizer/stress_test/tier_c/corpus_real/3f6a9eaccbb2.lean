import Mathlib.NumberTheory.DiophantineApproximation.ContinuedFractions

section Convergent
namespace Real
open Int
open GenContFract
end Real
end Convergent
namespace Real
variable {ξ : ℝ}

theorem lhs_exists_convs_eq_rat {q : ℚ}
    (h : |ξ - q| < 1 / (2 * (q.den : ℝ) ^ 2)) : ∃ n, (GenContFract.of ξ).convs n = q := by
  obtain ⟨n, hn⟩ := exists_rat_eq_convergent h
  exact ⟨n, hn.symm ▸ convs_eq_convergent ξ n⟩

end Real
