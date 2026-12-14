import Init.Data.List.Nat.Count

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace List
open Nat

theorem lhs_count_insert [BEq α] [LawfulBEq α] {a b : α} {l : List α} :
    count a (List.insert b l) = max (count a l) (if b == a then 1 else 0) := by
  simp only [List.insert, contains_eq_mem, decide_eq_true_eq, beq_iff_eq]
  split <;> rename_i h
  · split <;> rename_i h'
    · rw [Nat.max_def]
      simp only [beq_iff_eq] at h'
      split
      · have := List.count_pos_iff.mpr (h' ▸ h)
        omega
      · rfl
    · simp
  · rw [count_cons]
    split <;> rename_i h'
    · simp only [beq_iff_eq] at h'
      rw [count_eq_zero.mpr (h' ▸ h)]
      simp
    · simp

end List
