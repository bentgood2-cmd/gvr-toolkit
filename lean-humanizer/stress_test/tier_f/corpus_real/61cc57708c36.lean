import Mathlib.Tactic.Inclusion.Extension.Interval.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
namespace Inclusion
attribute [local grind unfold] WithBot.some WithTop.some
attribute [local grind norm ←] WithBot.coe_zero WithTop.coe_zero
  WithBot.none_eq_bot WithTop.none_eq_top
attribute [local grind norm] WithBot.coe_le_coe WithTop.coe_le_coe
attribute [local grind =] WithBot.coe_le_iff WithTop.le_coe_iff
variable {α β : Type*}

theorem Interval.lhs_eq_mem [Preorder α] [PartialOrder β] [DecidableLE α] (f : α ↪o β)
    {x y : β} {I J : Interval α} (hx : x ∈ I.map f) (hy : y ∈ J.map f) :
    (x = y) ∈ I.eq J := by
  apply ToSet.mem_of_eq_of_mem (propext le_antisymm_iff)
  exact IntervalBool.and_mem (Interval.le_mem f hx hy) (Interval.le_mem f hy hx)

end Inclusion
