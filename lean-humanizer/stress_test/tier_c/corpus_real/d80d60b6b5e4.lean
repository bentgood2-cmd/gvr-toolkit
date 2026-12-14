import Mathlib.RingTheory.MvPowerSeries.Rename

noncomputable section
open Finsupp Filter
variable {σ τ γ R S : Type*} (f : σ → τ) (g : τ → γ) [TendstoCofinite f]
namespace MvPowerSeries
section Semiring
variable [Semiring R] [Semiring S]
end Semiring
section CommSemiring
variable [CommSemiring R] [CommSemiring S]

theorem lhs_rename_X (i : σ) : rename f (X i : MvPowerSeries σ R) = X (f i) := by
  simpa using! rename_monomial f (single i 1) 1

end CommSemiring
end MvPowerSeries
end
