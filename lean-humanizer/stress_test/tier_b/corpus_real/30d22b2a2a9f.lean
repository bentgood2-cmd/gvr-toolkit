import Mathlib.Data.Finset.Card

open Function Multiset Nat
variable {α β : Type*}
namespace Finset
variable {s t : Finset α} {a b c : α}
section InsertErase
variable [DecidableEq α]
section
variable {a b c d e f : α}
end
end InsertErase
end Finset
open scoped Finset
section ToMultiset
variable [DecidableEq α] (m : Multiset α) (l : List α)
end ToMultiset
namespace Finset
variable {s t u : Finset α} {f : α → β} {n : ℕ}
section bij
variable {t : Finset β}

theorem lhs_card_bij (i : ∀ a ∈ s, β) (hi : ∀ a ha, i a ha ∈ t)
    (i_inj : ∀ a₁ ha₁ a₂ ha₂, i a₁ ha₁ = i a₂ ha₂ → a₁ = a₂)
    (i_surj : ∀ b ∈ t, ∃ a ha, i a ha = b) : #s = #t := by
  classical
  calc
    #s = #s.attach := card_attach.symm
    _ = #(s.attach.image fun a ↦ i a.1 a.2) := Eq.symm ?_
    _ = #t := ?_
  · apply card_image_of_injective
    intro ⟨_, _⟩ ⟨_, _⟩ h
    simpa using i_inj _ _ _ _ h
  · congr 1
    ext b
    constructor <;> intro h
    · obtain ⟨_, _, rfl⟩ := mem_image.1 h; apply hi
    · obtain ⟨a, ha, rfl⟩ := i_surj b h; exact mem_image.2 ⟨⟨a, ha⟩, by simp⟩

end bij
end Finset
