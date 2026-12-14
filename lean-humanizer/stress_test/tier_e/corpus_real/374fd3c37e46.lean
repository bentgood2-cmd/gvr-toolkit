import Mathlib.Order.Filter.Pi

open Set Function Filter
namespace Filter
variable {ι : Type*} {α : ι → Type*} {f f₁ f₂ : (i : ι) → Filter (α i)} {s : (i : ι) → Set (α i)}
  {p : ∀ i, α i → Prop}
section Pi

theorem lhs_mem_pi_pure {f : (i : ι) → α i} {s : Set ((i : ι) → α i)} :
    s ∈ pi (fun i ↦ pure (f i)) ↔ ∃ I : Set ι, I.Finite ∧ ∀ g, (∀ i ∈ I, g i = f i) → g ∈ s := by
  simp only [← principal_singleton, mem_pi_principal]
  simp [subset_def]

end Pi
end Filter
