import Mathlib.Order.ConditionallyCompleteLattice.WithTop

open Function OrderDual Set
variable {α β γ : Type*} {ι : Sort*}
section LE
namespace WithTop
variable [LE α]
end WithTop
end LE
section Preorder
variable [Preorder α]
end Preorder
namespace WithTop
variable [ConditionallyCompleteLinearOrderBot α]
end WithTop
section WithTopBot
end WithTopBot
section
variable [Preorder α]
end
section WithTopBot
namespace WithTop
variable [ConditionallyCompleteLinearOrderBot α] {f : ι → α}

theorem lhs_iSup_coe_eq_top : ⨆ x, (f x : WithTop α) = ⊤ ↔ ¬BddAbove (range f) := by
  rw [iSup_eq_top, not_bddAbove_iff]
  refine ⟨fun hf r => ?_, fun hf a ha => ?_⟩
  · rcases hf r (WithTop.coe_lt_top r) with ⟨i, hi⟩
    exact ⟨f i, ⟨i, rfl⟩, WithTop.coe_lt_coe.mp hi⟩
  · rcases hf (a.untop ha.ne) with ⟨-, ⟨i, rfl⟩, hi⟩
    exact ⟨i, by simpa only [WithTop.coe_untop _ ha.ne] using WithTop.coe_lt_coe.mpr hi⟩

end WithTop
end WithTopBot
