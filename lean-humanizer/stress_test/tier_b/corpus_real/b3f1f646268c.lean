import Mathlib.Order.Filter.IsBounded

open Set Function
variable {α β γ ι : Type*}
namespace Filter
section Relation
variable {r : α → α → Prop} {f g : Filter α}
section Preorder
variable [Preorder α] {f : Filter β} {u : β → α} {s : Set β}
end Preorder
end Relation
section add_and_sum
open Filter Set
variable {α : Type*} {f : Filter α}
variable {R : Type*}
variable [Preorder R]
end add_and_sum
section add_and_sum
variable {α R : Type*} [LinearOrder R] [Add R] {f : Filter α} [f.NeBot]
  [AddLeftMono R] [AddRightMono R]
  {u v : α → R}
end add_and_sum
section mul
end mul
section Nonempty
variable [Preorder α] [Nonempty α] {f : Filter β} {u : β → α}
end Nonempty
end Filter
open Filter
section Order
end Order
section MinMax
open Finset
end MinMax
section FrequentlyBounded
variable {R S : Type*} {F : Filter R} [LinearOrder R] [LinearOrder S]

theorem Monotone.lhs_isCoboundedUnder_le_of_isCobounded {f : R → S} (f_incr : Monotone f)
    [NeBot F] (cobdd : IsCobounded (· ≤ ·) F) :
    F.IsCoboundedUnder (· ≤ ·) f := by
  obtain ⟨l, hl⟩ := IsCobounded.frequently_ge cobdd
  exact IsCobounded.of_frequently_ge <| f_incr.frequently_ge_map_of_frequently_ge hl

end FrequentlyBounded
