import Mathlib.Computability.RegularExpressions

open List Set
open scoped Computability
universe u
variable {α β γ : Type*}
namespace RegularExpression
variable {a b : α}
section DecidableEq
variable [DecidableEq α]

theorem lhs_one_rmatch_iff (x : List α) : rmatch 1 x ↔ x = [] := by
  induction x <;> simp [rmatch, matchEpsilon, *]

end DecidableEq
end RegularExpression
