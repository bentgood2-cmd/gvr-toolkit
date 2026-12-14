import Mathlib.Probability.Kernel.Composition.MapComap

open MeasureTheory
open scoped ENNReal
namespace ProbabilityTheory
namespace Kernel
variable {α β γ : Type*} {mα : MeasurableSpace α} {mβ : MeasurableSpace β} {mγ : MeasurableSpace γ}
section MapComap
variable {γ δ : Type*} {mγ : MeasurableSpace γ} {mδ : MeasurableSpace δ} {f : β → γ} {g : γ → α}
end MapComap

theorem lhs_id_comap {f : α → β} (hf : Measurable f) : Kernel.id.comap f hf = deterministic f hf := by
  ext
  rw [Kernel.comap_apply _ hf, Kernel.deterministic_apply, Kernel.id_apply]

end Kernel
end ProbabilityTheory
