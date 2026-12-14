import Mathlib.RingTheory.DedekindDomain.AdicValuation.Valuation

noncomputable section
open WithZero Multiplicative IsDedekindDomain
variable {R : Type*} [CommRing R] [IsDedekindDomain R] {K S : Type*} [Field K] [CommSemiring S]
  [Algebra R K] [IsFractionRing R K] (v : HeightOneSpectrum R)
namespace IsDedekindDomain.HeightOneSpectrum
variable (K)
variable {K}
section IsTrivialOn
variable (k : Type*) [Field k] [Algebra k R] [Algebra k K] [IsScalarTower k R K]
end IsTrivialOn
section Localization
open Localization
open IsDedekindDomain
end Localization
section AbsoluteValue
open WithZeroMulInt NNReal
variable {b : ℝ≥0} (hb : 1 < b) (r : R) (x : K)
end AbsoluteValue
end IsDedekindDomain.HeightOneSpectrum
namespace Rat
open IsDedekindDomain.HeightOneSpectrum
variable {R : Type*} [CommRing R] [IsDedekindDomain R] [Algebra R ℚ] [IsFractionRing R ℚ]

theorem lhs_valuation_le_one_iff_den {𝔭 : HeightOneSpectrum R} {x : ℚ} :
    𝔭.valuation ℚ x ≤ 1 ↔ ↑x.den ∉ 𝔭.asIdeal := by
  have : CharZero R := ⟨.of_comp (f := algebraMap R ℚ) (by simpa using Nat.cast_injective)⟩
  have : (x.den : R) ≠ 0 := by simp
  simp [x.num_div_den, ← 𝔭.valuation_div_le_one_iff ℚ x.num this
    (Ideal.IsPrime.notMem_of_isCoprime_of_mem (mod_cast x.isCoprime_num_den.symm.intCast))]

end Rat
end
