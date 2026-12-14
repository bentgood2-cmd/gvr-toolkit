import Mathlib.Data.Multiset.AddSub

universe v
open List Nat
variable {α : Type*} {β : Type v}
namespace Multiset
section add
variable {s t u : Multiset α}
variable (p : α → Prop) [DecidablePred p]
end add
section Erase
variable [DecidableEq α] {s t : Multiset α} {a b : α}
end Erase
section sub
variable [DecidableEq α] {s t u : Multiset α} {a : α}

theorem lhs_sub_singleton (a : α) (s : Multiset α) : s - {a} = s.erase a := by
  ext
  simp only [count_sub, count_singleton]
  split <;> simp_all

end sub
end Multiset
