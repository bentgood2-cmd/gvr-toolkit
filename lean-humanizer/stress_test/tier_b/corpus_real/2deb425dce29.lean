import Mathlib.Data.Multiset.Filter

universe v
open List Subtype Nat Function
variable {α : Type*} {β : Type v} {γ : Type*}
namespace Multiset
section
variable (p : α → Prop) [DecidablePred p]
variable {p}
variable (p)

theorem lhs_map_filter_eq_filterMap (f : α → β) (p : α → Prop) [DecidablePred p] (s : Multiset α) :
    map f (filter p s) = filterMap (fun a => if p a then .some (f a) else .none) s := by
  induction s using Multiset.induction with
  | empty => simp
  | cons a s ih =>
    simp only [filter_cons, map_add, ih, filterMap_cons, Option.map_ite]; clear ih; congr
    split_ifs <;> simp

end
end Multiset
