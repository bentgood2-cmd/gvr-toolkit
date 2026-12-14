import Mathlib.Analysis.MeanInequalities

universe u v
open Finset NNReal
open scoped BigOperators
variable {ι : Type u} (s : Finset ι)
section GeomMeanLEArithMean
namespace Real
end Real
namespace NNReal
end NNReal
namespace Real
end Real
namespace ENNReal
end ENNReal
end GeomMeanLEArithMean
section HarmMeanLEGeomMean
namespace Real
end Real
end HarmMeanLEGeomMean
section Young
namespace Real
end Real
namespace NNReal
end NNReal
namespace ENNReal
end ENNReal
end Young
section HoelderMinkowski
namespace NNReal

theorem lhs_inner_le_Lp_mul_Lp_of_norm_le_one (f g : ι → ℝ≥0) {p q : ℝ}
    (hpq : p.HolderConjugate q) (hf : ∑ i ∈ s, f i ^ p ≤ 1) (hg : ∑ i ∈ s, g i ^ q ≤ 1) :
    ∑ i ∈ s, f i * g i ≤ 1 := by
  have hp : 0 < p.toNNReal := zero_lt_one.trans hpq.toNNReal.lt
  have hq : 0 < q.toNNReal := zero_lt_one.trans hpq.toNNReal.symm.lt
  calc
    ∑ i ∈ s, f i * g i ≤ ∑ i ∈ s, (f i ^ p / Real.toNNReal p + g i ^ q / Real.toNNReal q) :=
      Finset.sum_le_sum fun i _ => young_inequality_real (f i) (g i) hpq
    _ = (∑ i ∈ s, f i ^ p) / Real.toNNReal p + (∑ i ∈ s, g i ^ q) / Real.toNNReal q := by
      rw [sum_add_distrib, sum_div, sum_div]
    _ ≤ 1 / Real.toNNReal p + 1 / Real.toNNReal q := by gcongr
    _ = 1 := by simp_rw [one_div, hpq.toNNReal.inv_add_inv_eq_one]

end NNReal
end HoelderMinkowski
