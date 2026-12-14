import Mathlib.Probability.Kernel.IonescuTulcea.Traj

open Filter Finset Function MeasurableEquiv MeasurableSpace MeasureTheory Preorder ProbabilityTheory
open scoped ENNReal Topology
variable {X : ℕ → Type*}
section castLemmas
variable [∀ n, MeasurableSpace (X n)]
end castLemmas
section iterateInduction
end iterateInduction
variable [∀ n, MeasurableSpace (X n)]
section ProjectiveFamily
namespace MeasureTheory
variable {μ : (n : ℕ) → Measure (Π i : Iic n, X i)}

theorem lhs_isProjectiveLimit_nat_iff_p {μ : (I : Finset ℕ) → Measure (Π i : I, X i)}
    (hμ : IsProjectiveMeasureFamily μ) (ν : Measure (Π n, X n)) (a : ℕ) :
    IsProjectiveLimit ν μ ↔ ∀ ⦃n⦄, a ≤ n → ν.map (frestrictLe n) = μ (Iic n) := by
  refine ⟨fun h n _ ↦ h (Iic n), fun h I ↦ ?_⟩
  have := (I.subset_Iic_sup_id.trans (Iic_subset_Iic.2 (le_max_left (I.sup id) a)))
  rw [← restrict₂_comp_restrict this, ← Measure.map_map, ← frestrictLe, h (le_max_right _ _), ← hμ]
  all_goals fun_prop

end MeasureTheory
end ProjectiveFamily
