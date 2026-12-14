import Mathlib.MeasureTheory.Function.UniformIntegrable

noncomputable section
open scoped NNReal Topology
namespace MeasureTheory
open ENNReal Filter Set
variable {α β ι : Type*} {m : MeasurableSpace α} {μ : Measure α} [NormedAddCommGroup β]
  {f g : ι → α → β} {p : ℝ≥0∞}
namespace UniformIntegrable
end UniformIntegrable
section UnifIntegrable
namespace UnifIntegrable
end UnifIntegrable
section
variable {f : α → β}
end
section
variable {f : α → β}
end
variable {f : ℕ → α → β} {g : α → β}

theorem UnifIntegrable.lhs_unifIntegrable_of_ae_tendsto {κ : Type*} (u : Filter κ) [NeBot u]
    [IsCountablyGenerated u] {fn : ι → α → β} (hUI : UnifIntegrable fn p μ)
    (hfn : ∀ i, AEStronglyMeasurable (fn i) μ) :
    UnifIntegrable (fun (f : {g : α → β | ∃ ni : κ → ι,
      ∀ᵐ (x : α) ∂μ, Tendsto (fun n ↦ fn (ni n) x) u (𝓝 (g x))}) ↦ f.1) p μ := by
  refine unifIntegrable_iff'.2 fun ε hε ↦ ?_
  obtain ⟨δ, hδ, hδ'⟩ := (unifIntegrable_iff.1 hUI) ε hε
  refine ⟨δ, hδ, fun ⟨f, s, hs⟩ t ht hμt ↦ ?_⟩
  refine Lp.eLpNorm_le_of_ae_tendsto
    (Eventually.of_forall (f := u) fun n ↦ hδ' (s n) t hμt) ?_ ?_ ?_
  · exact fun n ↦ (hfn (s n)).mono_measure μ.restrict_le_self
  · exact (aestronglyMeasurable_of_tendsto_ae u (fun n ↦ hfn (s n)) hs).restrict
  · exact hs.filter_mono ae_restrict_le

end UnifIntegrable
end MeasureTheory
end
