import Mathlib.Probability.Process.Adapted

open Filter TopologicalSpace
open scoped MeasureTheory NNReal ENNReal Topology
namespace MeasureTheory
variable {Ω ι : Type*} {m : MeasurableSpace Ω} [Preorder ι] {f : Filtration ι m}
section Adapted
variable {β : ι → Type*} [∀ i, MeasurableSpace (β i)] {u v : (i : ι) → Ω → β i}
namespace Adapted
end Adapted
end Adapted
section StronglyAdapted
variable {β : ι → Type*} [∀ i, TopologicalSpace (β i)] {u v : (i : ι) → Ω → β i}
namespace StronglyAdapted
end StronglyAdapted
end StronglyAdapted
section Progressive
variable {β : Type*} {u v : ι → Ω → β}
namespace IsProgressive
variable {mi : MeasurableSpace ι} {mβ : MeasurableSpace β}
section Arithmetic
end Arithmetic
end IsProgressive
end Progressive
variable {β : Type*} [TopologicalSpace β] {u v : ι → Ω → β}
namespace IsStronglyProgressive
variable [MeasurableSpace ι]
section Arithmetic
end Arithmetic
end IsStronglyProgressive

theorem lhs_isStronglyProgressive_of_tendsto_p {γ} [MeasurableSpace ι] [PseudoMetrizableSpace β]
    (fltr : Filter γ) [fltr.NeBot] [fltr.IsCountablyGenerated] {U : γ → ι → Ω → β}
    (h : ∀ l, IsStronglyProgressive f (U l)) (h_tendsto : Tendsto U fltr (𝓝 u)) :
    IsStronglyProgressive f u := by
  intro i
  apply @stronglyMeasurable_of_tendsto (Set.Iic i × Ω) β γ
    (MeasurableSpace.prod _ (f i)) _ _ fltr _ _ _ _ fun l => h l i
  rw [tendsto_pi_nhds] at h_tendsto ⊢
  exact fun _ ↦ Tendsto.apply_nhds (h_tendsto _) _

end MeasureTheory
