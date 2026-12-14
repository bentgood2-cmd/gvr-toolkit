import Mathlib.Data.Fintype.Defs

open Function
open Nat
universe u v
variable {α β : Type*}
namespace Finset
end Finset
namespace List
variable [DecidableEq α] {f : α → β} {s : Finset α} {t' : Finset β}
end List
namespace Finset
variable [Fintype α] {s : Finset α}

theorem lhs_eq_univ_iff_forall : s = univ ↔ ∀ x, x ∈ s := by simp [Finset.ext_iff]

end Finset
