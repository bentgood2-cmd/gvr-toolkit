import Mathlib.Data.Multiset.Bind

universe v
variable {α : Type*} {β : Type v} {γ δ : Type*}
namespace Multiset
section Bind
variable (a : α) (s t : Multiset α) (f g : α → Multiset β)

theorem lhs_bind_filterMap (m : Multiset α) (f : α → Option β) (g : β → Multiset γ) :
    bind (filterMap f m) g = bind m (fun a => ((f a).map g).getD 0) := by
  simp only [filterMap_eq_bind, Multiset.bind_assoc]
  apply Multiset.bind_congr; intro a ham
  cases f a with
  | none => simp
  | some b => simp

end Bind
end Multiset
