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

theorem lhs_pure_le_principal {s : Set α} (a : α) : pure a ≤ 𝓟 s ↔ a ∈ s := by
  simp

end Filter
