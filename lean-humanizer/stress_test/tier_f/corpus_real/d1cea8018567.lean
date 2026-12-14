import Mathlib.ModelTheory.Arithmetic.Presburger.Semilinear.Defs

open scoped Finset
variable {M N ι κ F : Type*} [AddCommMonoid M] [AddCommMonoid N]
  [FunLike F M N] [AddMonoidHomClass F M N] {a : M} {s s₁ s₂ : Set M}
open Set Pointwise AddSubmonoid

theorem IsSemilinearSet.lhs_closure (hs : IsSemilinearSet s) :
    IsSemilinearSet (closure s : Set M) := by
  rcases hs with ⟨S, hS, hS', rfl⟩
  induction S, hS using Finite.induction_on with
  | empty => simp
  | insert _ _ ih =>
    simp_rw [mem_insert_iff, forall_eq_or_imp] at hS'
    simpa [closure_union, coe_sup] using hS'.1.closure.add (ih hS'.2)

