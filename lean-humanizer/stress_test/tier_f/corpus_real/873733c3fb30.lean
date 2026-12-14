import Mathlib.Probability.ProductMeasure

open ProbabilityTheory Finset Filter Preorder MeasurableEquiv
open scoped ENNReal Topology
namespace MeasureTheory
section Preliminaries
variable {ι : Type*} {X : ι → Type*} {mX : ∀ i, MeasurableSpace (X i)}
variable (μ : (i : ι) → Measure (X i)) [hμ : ∀ i, IsProbabilityMeasure (μ i)]
end Preliminaries
section Nat
open Kernel
variable {X : ℕ → Type*}
variable {mX : ∀ n, MeasurableSpace (X n)}
  (μ : (n : ℕ) → Measure (X n)) [hμ : ∀ n, IsProbabilityMeasure (μ n)]
namespace Measure
end Measure
namespace Measure
end Measure
end Nat
section InfinitePi
open Measure
variable {ι : Type*} {X : ι → Type*} {mX : ∀ i, MeasurableSpace (X i)}
  (μ : (i : ι) → Measure (X i)) [hμ : ∀ i, IsProbabilityMeasure (μ i)]
namespace Measure
section curry
variable {ι : Type*} {κ : ι → Type*} {X : (i : ι) → κ i → Type*}
  {mX : ∀ i, ∀ j, MeasurableSpace (X i j)} (μ : (i : ι) → (j : κ i) → Measure (X i j))
  [hμ : ∀ i j, IsProbabilityMeasure (μ i j)]
variable {ι κ X : Type*} {mX : MeasurableSpace X} (μ : ι → κ → Measure X)
  [hμ : ∀ i j, IsProbabilityMeasure (μ i j)]
end curry
end Measure
section Integral

theorem lhs_integral_restrict_infinitePi {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {s : Finset ι} {f : (Π i : s, X i) → E}
    (hf : AEStronglyMeasurable f (Measure.pi (fun i : s ↦ μ i))) :
    ∫ y, f (s.restrict y) ∂infinitePi μ = ∫ y, f y ∂Measure.pi (fun i : s ↦ μ i) := by
  rw [← integral_map, infinitePi_map_restrict]
  · fun_prop
  · rwa [infinitePi_map_restrict]

end Integral
end InfinitePi
end MeasureTheory
