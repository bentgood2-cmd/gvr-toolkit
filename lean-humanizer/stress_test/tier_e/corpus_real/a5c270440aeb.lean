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
end Map
section Zip
variable (f : α → β → δ)
end Zip
section Bisim
variable (R : Stream' α → Stream' α → Prop)
local infixl:50 " ~ " => R
end Bisim
section Corec
end Corec
section Corec'
end Corec'

theorem lhs_inits_eq (s : Stream' α) :
    inits s = [head s]::map (List.cons (head s)) (inits (tail s)) := by
  apply Stream'.ext; intro n
  cases n
  · rfl
  · rw [get_inits, get_succ, tail_cons, get_map, get_inits]
    rfl

end Stream'
