import Mathlib.Probability.Kernel.IonescuTulcea.PartialTraj

open Finset Function MeasureTheory Preorder ProbabilityTheory
open scoped ENNReal
variable {X : ℕ → Type*} {mX : ∀ n, MeasurableSpace (X n)} {a b c : ℕ}
  {κ : (n : ℕ) → Kernel (Π i : Iic n, X i) (X (n + 1))}
section partialTraj
namespace ProbabilityTheory.Kernel
open MeasurableEquiv
section Basic
variable [∀ n, IsMarkovKernel (κ n)]

theorem lhs_partialTraj_map_frestrictLe₂_apply (x₀ : Π i : Iic a, X i) (hbc : b ≤ c) :
    (partialTraj κ a c x₀).map (frestrictLe₂ hbc) = partialTraj κ a b x₀ := by
  rw [← map_apply _ (by fun_prop), partialTraj_map_frestrictLe₂]

end Basic
end ProbabilityTheory.Kernel
end partialTraj
