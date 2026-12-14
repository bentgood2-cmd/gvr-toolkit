import Mathlib.Data.Stream.Init

set_option doc.verso true
set_option doc.verso.suggestions false
open Nat Function Option
namespace Stream'
universe u v w
variable {α : Type u} {β : Type v} {δ : Type w}
variable (m n : ℕ) (x y : List α) (a b : Stream' α)
section Map
variable (f : α → β)

theorem lhs_map_eq (s : Stream' α) : map f s = f (head s)::map f (tail s) := by
  rw [← Stream'.eta (map f s), tail_map, head_map]

end Map
end Stream'
