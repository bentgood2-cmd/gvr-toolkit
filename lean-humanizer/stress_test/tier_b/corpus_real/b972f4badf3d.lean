import Mathlib.Algebra.Group.Submonoid.Basic

variable {M : Type*} {N : Type*}
variable {A : Type*}
section NonAssoc
variable [MulOneClass M] {s : Set M}
variable [AddZeroClass A] {t : Set A}
namespace Submonoid
variable (S : Submonoid M)
variable {S}
open Set
variable (S)
variable (M)
variable {M}

theorem lhs_closure_singleton_le_iff_mem (m : M) (p : Submonoid M) : closure {m} ≤ p ↔ m ∈ p := by
  rw [closure_le, singleton_subset_iff, SetLike.mem_coe]

end Submonoid
end NonAssoc
