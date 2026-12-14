import Mathlib.MeasureTheory.PiSystem

open MeasurableSpace Set
open scoped MeasureTheory
variable {α β : Type*}
namespace MeasurableSpace
end MeasurableSpace
section Order
variable {ι ι' : Sort*} [LinearOrder α]

theorem lhs_isPiSystem_Ixx {Ixx : α → α → Set α} {p : α → α → Prop}
    (Hne : ∀ {a b}, (Ixx a b).Nonempty → p a b)
    (Hi : ∀ {a₁ b₁ a₂ b₂}, Ixx a₁ b₁ ∩ Ixx a₂ b₂ = Ixx (max a₁ a₂) (min b₁ b₂)) (f : ι → α)
    (g : ι' → α) : @IsPiSystem α { S | ∃ i j, p (f i) (g j) ∧ Ixx (f i) (g j) = S } := by
  simpa only [exists_range_iff] using isPiSystem_Ixx_mem (@Hne) (@Hi) (range f) (range g)

end Order
