import Init.Data.List.MinMaxIdx

open Std
open scoped OppositeOrderInstances
set_option doc.verso true
set_option linter.missingDocs true
set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace List

theorem lhs_minIdxOn_le_of_apply_getElem_le_apply_getElem [LE β] [DecidableLE β] [IsLinearPreorder β]
    {f : α → β} {xs : List α} (h : xs ≠ []) {i : Nat} (hi : i < xs.length)
    (hi' : ∀ j, (_ : j < xs.length) → f xs[i] ≤ f xs[j]) :
    xs.minIdxOn f h ≤ i := by
  apply List.minIdxOn_le_of_apply_getElem_le_apply_minOn h hi
  simp only [List.le_apply_minOn_iff, List.mem_iff_getElem]
  rintro _ ⟨j, hj, rfl⟩
  exact hi' _ hj

end List
