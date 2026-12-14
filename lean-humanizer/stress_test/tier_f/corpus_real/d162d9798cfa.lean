import Mathlib.Data.TypeVec

universe u v w x
namespace TypeVec
variable {n : ℕ}
open scoped MvFunctor
section
end
section Liftp'
open Nat
open Function (uncurry)
section
end

theorem lhs_prod_id : ∀ {n} {α β : TypeVec.{u} n}, (id ⊗' id) = (id : α ⊗ β ⟹ _) := by
  intros
  ext i a
  induction i with
  | fz => cases a; rfl
  | fs _ i_ih => apply i_ih

end Liftp'
end TypeVec
