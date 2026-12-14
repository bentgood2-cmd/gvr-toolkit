import Mathlib.Data.Nat.Choose.Multinomial

open Finset
open scoped Nat
namespace Nat
variable {α : Type*} (s : Finset α) (f : α → ℕ) {a b : α} (n : ℕ)
variable {s f}
end Nat
namespace Finsupp
variable {α : Type*}
end Finsupp
namespace Multiset
variable {α : Type*}
end Multiset
namespace Finset
open _root_.Nat
variable {α R : Type*} [DecidableEq α]
section Semiring
variable [Semiring R]
open scoped Function -- required for scoped `on` notation
end Semiring
section CommSemiring
variable [CommSemiring R] {f : α → R} {s : Finset α}
end CommSemiring
end Finset
namespace Nat
variable {ι : Type*} {s : Finset ι} {f : ι → ℕ}
end Nat
namespace Sym
variable {n : ℕ} {α : Type*} [DecidableEq α]
end Sym
namespace List

theorem lhs_toFinsupp_sum {α : Type*} [AddCommMonoid α] [DecidableEq α] (l : List α) :
    l.toFinsupp.sum (fun _ a ↦ a) = l.sum := by
  match l with
  | nil => simp
  | x :: l =>
    simp only [toFinsupp_cons_eq_single_add_embDomain, sum_cons]
    rw [Finsupp.sum_add_index (by simp) (by simp)]
    simp [Finsupp.sum_embDomain, l.toFinsupp_sum]

end List
