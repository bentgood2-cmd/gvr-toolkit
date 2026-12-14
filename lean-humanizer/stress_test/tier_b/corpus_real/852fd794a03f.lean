import Mathlib.SetTheory.Ordinal.Basic

noncomputable section
open Function Cardinal Set Equiv Order
open scoped Cardinal InitialSeg
universe u v w
variable {α : Type u} {β : Type v} {γ : Type w}
  {r : α → α → Prop} {s : β → β → Prop} {t : γ → γ → Prop}
namespace WellOrder
end WellOrder
namespace Ordinal
end Ordinal
namespace Cardinal
open Ordinal

theorem lhs_ord_pos {a : Cardinal} : 0 < a.ord ↔ 0 < a := by
  rw [← ord_zero, ord_lt_ord]

end Cardinal
end
