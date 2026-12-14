import Mathlib.Analysis.SpecialFunctions.Elliptic.Weierstrass

open Module Filter
open scoped Topology Nat
noncomputable section
variable {M : Type*} [AddCommMonoid M] [TopologicalSpace M] (L : PeriodPair)
namespace PeriodPair
section weierstrassPExcept
end weierstrassPExcept
section weierstrassP
end weierstrassP
section derivWeierstrassPExcept
end derivWeierstrassPExcept
section Periodicity
end Periodicity
section derivWeierstrassP
end derivWeierstrassP
section AnalyticWeierstrassPExcept
end AnalyticWeierstrassPExcept
section AnalyticderivWeierstrassPExcept
end AnalyticderivWeierstrassPExcept
section Analytic

theorem lhs_meromorphic_derivWeierstrassP : Meromorphic ℘'[L] := by
  rw [← deriv_weierstrassP]
  fun_prop

end Analytic
end PeriodPair
end
