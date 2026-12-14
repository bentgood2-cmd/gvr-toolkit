import Mathlib.SetTheory.Cardinal.Cofinality.Ordinal

open Function Cardinal Set Order
open scoped Ordinal
universe u v w
variable {α γ : Type u} {β : Type v}
namespace Ordinal
section LinearOrder
variable [LinearOrder β] [LinearOrder γ]
end LinearOrder

theorem _root_.Cardinal.lhs_sSup_lt_of_lt_cof_ord {s : Set Cardinal.{u}} {a : Cardinal.{u}}
    (ha : #s < (Cardinal.lift.{u + 1} a).ord.cof) (hs : ∀ i ∈ s, i < a) : sSup s < a := by
  rw [← ord_lt_ord, sSup_ord]
  apply Ordinal.sSup_lt_of_lt_cof
  · simpa [mk_image_eq ord_injective]
  · simpa

end Ordinal
