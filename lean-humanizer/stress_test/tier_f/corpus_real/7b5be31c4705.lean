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

theorem lhs_infinitePi_pi_univ [Countable ι] {t : (i : ι) → Set (X i)}
    (mt : ∀ i : ι, MeasurableSet (t i)) :
    infinitePi μ (Set.univ.pi t) = ∏' i, μ i (t i) := by
  rw [infinitePi_pi_of_countable, tprod_univ (f := fun i ↦ μ i (t i))]
  · simpa [Set.countable_univ_iff]
  · measurability

end Measure
end InfinitePi
end MeasureTheory
