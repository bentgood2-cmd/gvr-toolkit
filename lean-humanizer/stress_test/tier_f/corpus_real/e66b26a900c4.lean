import Mathlib.MeasureTheory.Measure.HasOuterApproxClosedProd

open BoundedContinuousFunction MeasureTheory Filter Set ENNReal NNReal MeasurableSpace
open scoped Topology ENNReal NNReal
namespace Measure
variable {ι κ Z T : Type*} {X : ι → Type*} {Y : κ → Type*}
  {mX : ∀ i, MeasurableSpace (X i)} [∀ i, TopologicalSpace (X i)] [∀ i, BorelSpace (X i)]
  [∀ i, HasOuterApproxClosed (X i)]
  {mY : ∀ j, MeasurableSpace (Y j)} [∀ j, TopologicalSpace (Y j)] [∀ j, BorelSpace (Y j)]
  [∀ j, HasOuterApproxClosed (Y j)]
  {mZ : MeasurableSpace Z} [TopologicalSpace Z] [BorelSpace Z] [HasOuterApproxClosed Z]
  {mT : MeasurableSpace T} [TopologicalSpace T] [BorelSpace T] [HasOuterApproxClosed T]
section fintype
variable [Fintype ι] [Fintype κ]
end fintype
section finite
variable [Finite ι] [Finite κ]

theorem lhs_ext_of_integral_prod_mul_prod_boundedContinuousFunction_p
    {μ ν : Measure ((Π i, X i) × (Π j, Y j))} [IsFiniteMeasure μ] [IsFiniteMeasure ν]
    (h : ∀ (f : (Π i, X i) →ᵇ ℝ) (g : (Π j, Y j) →ᵇ ℝ),
      ∫ p, f p.1 * g p.2 ∂μ = ∫ p, f p.1 * g p.2 ∂ν) :
    μ = ν := by
  have := Fintype.ofFinite ι; have := Fintype.ofFinite κ
  refine ext_of_integral_prod_mul_prod_boundedContinuousFunction fun f g ↦ ?_
  convert!
    h (∏ i, (f i).compContinuous ⟨Function.eval i, by fun_prop⟩)
      (∏ j, (g j).compContinuous ⟨Function.eval j, by fun_prop⟩) <;> simp

end finite
end Measure
