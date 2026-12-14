import Mathlib.AlgebraicTopology.SimplexCategory.DeltaZeroIter

open CategoryTheory
open scoped Simplicial
namespace SimplexCategory

theorem lhs_σ₀Iter_coe_eq_of_le (i : ℕ) {n m : ℕ}
    (j : Fin (m + 1)) (hi : n + i = m := by lia) (hj : j.val ≤ i := by grind) :
    dsimp% (σ₀Iter i hi j).val = 0 := by
  obtain rfl | hj := hj.eq_or_lt
  · rw [σ₀Iter_coe_eq_of_ge .., tsub_self]
  · exact σ₀Iter_coe_eq_of_lt ..

end SimplexCategory
