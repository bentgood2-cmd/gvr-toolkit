import Mathlib.Algebra.BigOperators.ModEq

set_option doc.verso true
set_option doc.verso.suggestions false
namespace Nat
variable {α : Type*} {n : ℕ} {l : List α} {f g : α → ℕ}
namespace ModEq
end ModEq
end Nat
namespace Int
variable {α : Type*} {n : ℤ} {l : List α} {f g : α → ℤ}
namespace ModEq

theorem lhs_multisetSum_zero {s : Multiset ℤ} (h : ∀ x ∈ s, x ≡ 0 [ZMOD n]) : s.sum ≡ 0 [ZMOD n] := by
  simpa using multisetSum_map_zero h

end ModEq
end Int
