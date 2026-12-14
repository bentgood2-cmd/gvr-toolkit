import Mathlib.Order.Filter.Map

open Function Set Order
open scoped symmDiff
universe u v w x y
namespace Filter
variable {α β γ δ : Type*} {ι : Sort*} {F : Filter α} {G : Filter β}
section Map
variable {f : Filter α} {m : α → β} {m' : β → γ} {s : Set α} {t : Set β}
end Map
section Comap
variable {f : α → β} {l : Filter β} {p : α → Prop} {s : Set α}
end Comap
section
attribute [local instance] Filter.monad
end
section Map
variable {f f₁ f₂ : Filter α} {g g₁ g₂ : Filter β} {m : α → β} {s : Set α} {t : Set β}
section comm
variable {φ : α → β} {θ : α → γ} {ψ : β → δ} {ρ : γ → δ}
end comm
section
open Filter
end
section KernMap
variable {m : α → β} {f : Filter α}
end KernMap

theorem lhs_comap_sSup {s : Set (Filter β)} {m : α → β} : comap m (sSup s) = ⨆ f ∈ s, comap m f := by
  simp only [sSup_eq_iSup, comap_iSup]

end Map
end Filter
