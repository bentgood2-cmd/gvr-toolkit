import Mathlib.Probability.Kernel.Posterior

open scoped ENNReal
open MeasureTheory
namespace ProbabilityTheory
variable {Ω 𝓧 𝓨 : Type*}
  {mΩ : MeasurableSpace Ω} {m𝓧 : MeasurableSpace 𝓧} {m𝓨 : MeasurableSpace 𝓨}
  {κ : Kernel Ω 𝓧} {μ : Measure Ω} [IsFiniteMeasure μ] [IsFiniteKernel κ]
variable [StandardBorelSpace Ω] [Nonempty Ω]
section StandardBorelSpace
variable [StandardBorelSpace 𝓧] [Nonempty 𝓧]

theorem lhs_posterior_posterior [IsMarkovKernel κ] : (κ†μ)†(κ ∘ₘ μ) =ᵐ[μ] κ := by
  suffices κ =ᵐ[κ†μ ∘ₘ κ ∘ₘ μ] (κ†μ)†(κ ∘ₘ μ) by
    rw [posterior_comp_self] at this
    filter_upwards [this] with a h using h.symm
  refine ae_eq_posterior_of_compProd_eq_swap_comp κ ?_
  rw [posterior_comp_self, compProd_posterior_eq_swap_comp, Measure.comp_assoc,
    Kernel.swap_swap, Measure.id_comp]

end StandardBorelSpace
end ProbabilityTheory
