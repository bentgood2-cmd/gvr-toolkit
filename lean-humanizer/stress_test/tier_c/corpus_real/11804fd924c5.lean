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

theorem lhs_cons_eq_append (x : α) (xs : Fin n → α) :
    cons x xs = append (cons x Fin.elim0) xs ∘ Fin.cast (Nat.add_comm ..) := by
  funext i; simp [append_left_eq_cons]

end Append
end Tuple
end Fin
