import Mathlib.FieldTheory.Extension

open Polynomial
namespace IntermediateField
variable (F E K : Type*) [Field F] [Field E] [Field K] [Algebra F E] [Algebra F K] {S : Set E}
variable {F E K}
namespace Lifts
variable {L₁ L₂ : Lifts F E K}

theorem lhs_eq_iff : L₁ = L₂ ↔
    ∃ h : L₁.carrier = L₂.carrier, L₂.emb.comp (inclusion h.le) = L₁.emb := by
  rw [eq_iff_le_carrier_eq, le_iff]
  exact ⟨fun h ↦ ⟨h.2, h.1.2⟩, fun h ↦ ⟨⟨h.1.le, h.2⟩, h.1⟩⟩

end Lifts
end IntermediateField
