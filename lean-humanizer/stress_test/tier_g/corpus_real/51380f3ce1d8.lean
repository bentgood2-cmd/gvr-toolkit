import Mathlib.SetTheory.ZFC.Cardinal

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v
open Cardinal
namespace ZFSet
variable {x y : ZFSet.{u}}

theorem lhs_iSup_card_le_card_iUnion {α} [Small.{v, u} α] {f : α → ZFSet.{v}} :
    ⨆ i, card (f i) ≤ card (⋃ i, f i) := by
  simpa [cardinalMk_coe_sort, ← coe_iUnion, ← lift_iSup bddAbove_of_small, -mem_iUnion] using
    iSup_mk_le_mk_iUnion (f := SetLike.coe ∘ f)

end ZFSet
