import Mathlib.MeasureTheory.MeasurableSpace.CountablyGenerated

open Set
open scoped MeasureTheory
namespace MeasurableSpace
variable {α β : Type*}
section CountablyGeneratedAtom
variable {mα : MeasurableSpace α} [CountablyGenerated α]
end CountablyGeneratedAtom
section SeparatesPoints
variable (α)
open Function

theorem lhs_measurableEquiv_nat_bool_of_countablyGenerated [MeasurableSpace α]
    [CountablyGenerated α] [SeparatesPoints α] :
    ∃ s : Set (ℕ → Bool), Nonempty (α ≃ᵐ s) := by
  use range (mapNatBool α), Equiv.ofInjective _ <|
    injective_mapNatBool _,
    Measurable.subtype_mk <| measurable_mapNatBool _
  simp_rw +instances [← generateFrom_natGeneratingSequence α]
  apply measurable_generateFrom
  rintro _ ⟨n, rfl⟩
  rw [← Equiv.image_eq_preimage_symm _ _]
  refine ⟨{y | y n}, by measurability, ?_⟩
  rw [← Equiv.preimage_eq_iff_eq_image]
  simp [mapNatBool]

end SeparatesPoints
end MeasurableSpace
