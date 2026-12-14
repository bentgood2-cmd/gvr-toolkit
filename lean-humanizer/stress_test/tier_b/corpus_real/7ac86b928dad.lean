import Mathlib.Basic.Rel

variable {α β γ δ : Type*} {ι : Sort*}
namespace SetRel
variable {R R₁ R₂ : SetRel α β} {S : SetRel β γ} {s s₁ s₂ : Set α} {t t₁ t₂ : Set β} {u : Set γ}
  {a a₁ a₂ : α} {b : β} {c : γ}

theorem lhs_comp_empty (R : SetRel α β) : R ○ (∅ : SetRel β γ) = ∅ := by grind

end SetRel
