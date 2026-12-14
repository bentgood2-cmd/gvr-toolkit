import Mathlib.RingTheory.DedekindDomain.AdicValuation.Completion

noncomputable section
open WithZero Multiplicative IsDedekindDomain
variable {R : Type*} [CommRing R] [IsDedekindDomain R] {K S : Type*} [Field K] [CommSemiring S]
  [Algebra R K] [IsFractionRing R K] (v : HeightOneSpectrum R)
namespace IsDedekindDomain.HeightOneSpectrum
variable (K)
section Notation
open Lean.PrettyPrinter.Delaborator
end Notation
namespace adicCompletion
open UniformSpace MonoidWithZeroHom MonoidWithZeroHom.ValueGroup₀ Filter Topology Valuation
end adicCompletion
variable (R)

theorem lhs_notMem_adicCompletionIntegers {x : v.adicCompletion K} :
    x ∉ v.adicCompletionIntegers K ↔ 1 < Valued.v x := by
  rw [not_congr <| mem_adicCompletionIntegers R K v]
  exact not_le

end IsDedekindDomain.HeightOneSpectrum
end
