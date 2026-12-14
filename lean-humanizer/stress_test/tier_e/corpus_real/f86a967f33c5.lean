import Mathlib.ModelTheory.Algebra.Ring.Basic

variable {α : Type*}
namespace FirstOrder
namespace Ring
open ringFunc Language

theorem lhs_card_ring : card Language.ring = 5 := by
  have : Fintype.card Language.ring.Symbols = 5 := rfl
  simp [Language.card, this]

end Ring
end FirstOrder
