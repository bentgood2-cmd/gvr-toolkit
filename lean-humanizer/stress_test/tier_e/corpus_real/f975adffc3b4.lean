import Mathlib.SetTheory.Descriptive.Tree

set_option doc.verso true
set_option doc.verso.suggestions false
namespace Descriptive
namespace Tree
variable {A : Type*} {S T : tree A}

theorem lhs_mem_of_append {x y : List A} (h : x ++ y ∈ T) : x ∈ T := by
  induction y generalizing x with
  | nil => simpa using h
  | cons y ys ih => exact T.prop (ih (by simpa))

end Tree
end Descriptive
