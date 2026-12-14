import Mathlib.RingTheory.MvPowerSeries.Evaluation

namespace MvPowerSeries
open scoped Topology
open Filter MvPolynomial RingHom Set TopologicalSpace UniformSpace
section
variable {σ : Type*}
variable {R : Type*} [CommRing R] [TopologicalSpace R]
variable {S : Type*} [CommRing S] [TopologicalSpace S]
variable {φ : R →+* S}
open WithPiTopology
variable [IsTopologicalRing S] [IsLinearTopology S S]
end
section Evaluation
open WithPiTopology
variable {σ : Type*}
variable {R : Type*} [CommRing R] [UniformSpace R]
variable {S : Type*} [CommRing S] [UniformSpace S]
variable {φ : R →+* S}
variable {a : σ → S}
variable (φ a)
variable [IsTopologicalSemiring R] [IsUniformAddGroup R]
    [IsUniformAddGroup S] [CompleteSpace S] [T2Space S]
    [IsTopologicalRing S] [IsLinearTopology S S]
variable {φ a}

theorem lhs_uniformContinuous_eval₂ (hφ : Continuous φ) (ha : HasEval a) :
    UniformContinuous (eval₂ φ a) := by
  rw [← coe_eval₂Hom hφ ha]
  exact uniformContinuous_uniformly_extend
    toMvPowerSeries_isUniformInducing
    denseRange_toMvPowerSeries
    (toMvPowerSeries_uniformContinuous hφ ha)

end Evaluation
end MvPowerSeries
