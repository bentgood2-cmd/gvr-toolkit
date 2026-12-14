import Mathlib.Basic.SetLike.Basic

namespace SetLike
variable {A : Type*} {B : Type*} [i : SetLike A B]
section Delab
open Lean PrettyPrinter.Delaborator SubExpr
end Delab
variable (p q : A)
variable {p q}

theorem lhs_mem_of_subsingleton [Subsingleton B] (S : A) [h : Nonempty S] {b : B} : b ∈ S := by
  obtain ⟨s, hs⟩ := nonempty_subtype.mp h
  simpa [Subsingleton.elim b s]

end SetLike
