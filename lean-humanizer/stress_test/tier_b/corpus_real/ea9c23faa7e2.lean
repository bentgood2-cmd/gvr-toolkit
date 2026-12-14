import Mathlib.RingTheory.LaurentSeries

universe u
open scoped PowerSeries
open HahnSeries Polynomial
noncomputable section
variable {R : Type*}
namespace LaurentSeries
section
end
section HasseDeriv
variable [Semiring R] {V : Type*} [AddCommGroup V] [Module R V]
end HasseDeriv
section Semiring
variable [Semiring R]
end Semiring
end LaurentSeries
namespace PowerSeries
open LaurentSeries
variable {R' : Type*} [Semiring R] [Ring R'] (f g : R⟦X⟧) (f' g' : R'⟦X⟧)
end PowerSeries
namespace RatFunc
open scoped LaurentSeries
variable {F : Type u} [Field F] (p q : F[X])
end RatFunc
section AdicValuation
open scoped WithZero
variable (K : Type*) [Field K]
namespace PowerSeries
set_option linter.style.whitespace false in -- manual alignment is not recognised
open IsDedekindDomain.HeightOneSpectrum WithZero
variable {K}
end PowerSeries
namespace RatFunc
open IsDedekindDomain.HeightOneSpectrum PowerSeries
open scoped LaurentSeries
end RatFunc
namespace LaurentSeries
open IsDedekindDomain.HeightOneSpectrum PowerSeries RatFunc WithZero

theorem lhs_valuation_X_pow (s : ℕ) :
    Valued.v (((X : K⟦X⟧) : K⸨X⸩) ^ s) = exp (-(s : ℤ)) := by
  rw [map_pow, valuation_def, ← LaurentSeries.coe_algebraMap,
    valuation_of_algebraMap, intValuation_X, ← exp_nsmul, smul_neg, nsmul_one]

end LaurentSeries
end AdicValuation
end
