import Mathlib.Data.List.Sort

namespace List
section sort
variable {α β : Type*} (r : α → α → Prop) (s : β → β → Prop)
variable [DecidableRel r] [DecidableRel s]
local infixl:50 " ≼ " => r
local infixl:50 " ≼ " => s
section InsertionSort
section Correctness

theorem lhs_perm_insertionSort (l : List α) : insertionSort r l ~ l := by
  induction l <;> grind [List.Perm, perm_orderedInsert]

end Correctness
end InsertionSort
end sort
end List
