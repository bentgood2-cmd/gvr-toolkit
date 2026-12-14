import Init.Data.List.MinMax

open Std
set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace List
open Nat

theorem lhs_min_eq_iff [Min α] [LE α] {l : List α} [IsLinearOrder α] [LawfulOrderMin α] (hl : l ≠ []) :
    l.min hl = a ↔ a ∈ l ∧ ∀ b, b ∈ l → a ≤ b := by
  simpa [min?_eq_some_min hl] using (min?_eq_some_iff (xs := l))

end List
