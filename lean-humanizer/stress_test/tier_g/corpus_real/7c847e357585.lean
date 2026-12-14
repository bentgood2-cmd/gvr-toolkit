import Mathlib.Data.List.TakeDrop

open Nat hiding one_pos
namespace List
universe u v w
variable {α : Type u} {l₁ l₂ : List α}
section TailDropLast
variable (l : List α) (n : ℕ)
end TailDropLast
section TakeI
variable [Inhabited α]
end TakeI
section TakeD
end TakeD
section Filter
variable (p)
variable (p : α → Bool)

theorem lhs_span_eq_takeWhile_dropWhile (l : List α) : span p l = (takeWhile p l, dropWhile p l) := by
  simpa using! span.loop_eq_take_drop p l []

end Filter
end List
