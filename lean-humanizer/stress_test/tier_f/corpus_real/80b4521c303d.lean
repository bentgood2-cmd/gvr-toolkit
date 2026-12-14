import Mathlib.Data.Finset.Union

variable {α β γ : Type*} {s s₁ s₂ : Finset α} {t t₁ t₂ : α → Finset β}
namespace Finset
section DisjiUnion
section DecidableEq
variable [DecidableEq β] {s : Finset α} {t : Finset β} {f : α → β}
end DecidableEq
variable {f : α → β} {op : β → β → β} [hc : Std.Commutative op] [ha : Std.Associative op]
end DisjiUnion
section BUnion
variable [DecidableEq β]

theorem lhs_biUnion_congr (hs : s₁ = s₂) (ht : ∀ a ∈ s₁, t₁ a = t₂ a) :
    s₁.biUnion t₁ = s₂.biUnion t₂ := by
  grind

end BUnion
end Finset
