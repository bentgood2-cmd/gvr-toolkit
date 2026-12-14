import Mathlib.RingTheory.MvPowerSeries.Substitution

namespace MvPowerSeries
variable {σ : Type*}
  {A : Type*} [CommSemiring A]
  {R : Type*} [CommRing R] [Algebra A R]
  {τ : Type*}
  {S : Type*} [CommRing S] [Algebra A S] [Algebra R S] [IsScalarTower A R S]
open WithPiTopology
attribute [local instance] DiscreteTopology.instContinuousSMul
variable {a : σ → MvPowerSeries τ S}
variable {a : σ → MvPowerSeries τ S}
variable
    {T : Type*} [CommRing T]
    [UniformSpace T] [T2Space T] [CompleteSpace T]
    [IsUniformAddGroup T] [IsTopologicalRing T] [IsLinearTopology T T] [Algebra R T]
    {ε : MvPowerSeries τ S →ₐ[R] T}
variable [Algebra S T] [IsScalarTower R S T]
variable {υ : Type*}
  {T : Type*} [CommRing T] [Algebra R T] [Algebra S T] [IsScalarTower R S T]
  {b : τ → MvPowerSeries υ T}
section
variable (w : τ → ℕ)
end
section truncTotal
open Finset
variable {f : MvPowerSeries σ R} [Finite τ] {x : σ → ℕ} {k : ℕ}

theorem lhs_truncTotal_subst_eq_truncTotal_subst_truncTotal_of_le (ha : HasSubst a)
    (hx : ∀ i, k ≤ x i) :
    (f.subst a).truncTotal k = (f.subst
      fun i ↦ ((a i).truncTotal (x i)).toMvPowerSeries).truncTotal k := by
  classical
  ext d
  by_cases hd : d.degree < k
  · rw [coeff_truncTotal _ hd, coeff_truncTotal _ hd, coeff_subst ha, coeff_subst, finsum_congr]
    · intro n
      simp_rw [Finsupp.prod, coeff_prod]
      congr! 3 with l hl i hi
      obtain ⟨hl₁, -⟩ := mem_finsuppAntidiag.mp hl
      have : (l i).degree ≤ d.degree :=
        hl₁ ▸ Finsupp.degree_mono (single_le_sum_of_canonicallyOrdered hi)
      exact mod_cast (coeff_truncTotal_pow _ (by nlinarith [hx i])).symm
    · exact ha.truncTotal
  simp_rw [coeff_truncTotal_eq_zero _ (not_lt.mp hd)]

end truncTotal
end MvPowerSeries
