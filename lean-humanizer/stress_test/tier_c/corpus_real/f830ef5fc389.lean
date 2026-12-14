import Mathlib.Data.Fin.Tuple.Basic

universe u v
namespace Fin
variable {m n : ℕ}
open Function
section Tuple
variable {α : Fin (n + 1) → Sort u} (x : α 0) (q : ∀ i, α i) (p : ∀ i : Fin n, α i.succ) (i : Fin n)
  (y : α i.succ) (z : α 0)
section Preorder
variable {α : Fin (n + 1) → Type*}
end Preorder
section Append
variable {α : Sort*}
end Append
section Repeat
variable {α : Sort*}
end Repeat
end Tuple
section TupleRight
variable {α : Fin (n + 1) → Sort*} (x : α (last n)) (q : ∀ i, α i)
  (p : ∀ i : Fin n, α i.castSucc) (i : Fin n) (y : α i.castSucc) (z : α (last n))
end TupleRight
section InsertNth
variable {α : Fin (n + 1) → Sort*} {β : Sort*}
section Preorder
variable {α : Fin (n + 1) → Type*} [∀ i, Preorder (α i)]
end Preorder
open Set
end InsertNth
section Find
variable {p q : Fin n → Prop} [DecidablePred p] [DecidablePred q] {i j : Fin n}

theorem lhs_find_eq_dite {p : Fin (n + 1) → Prop} [DecidablePred p] (h : ∃ i, p i) :
    Fin.find p h = if h0 : p 0 then 0 else
    (Fin.find (fun k => p k.succ) <| (exists_fin_succ.mp h).resolve_left h0).succ := by
  split_ifs
  · grind [find_eq_zero]
  · grind [find_of_not_zero]

end Find
end Fin
