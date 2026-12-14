import Mathlib.RingTheory.PrincipalIdealDomain

universe u v
variable {R : Type u} {M : Type v}
open Set Function
open Submodule
section
variable [Semiring R] [AddCommMonoid M] [Module R M]
variable (R)
end
namespace Submodule.IsPrincipal
variable [AddCommMonoid M]
section Semiring
variable [Semiring R] [Module R M]
end Semiring
section CommSemiring
variable [CommSemiring R] [Module R M]
end CommSemiring
end Submodule.IsPrincipal
namespace IsBezout
section
variable [Ring R]
variable (x y : R) [(Ideal.span {x, y}).IsPrincipal]
end
variable [CommRing R] (x y z : R) [(Ideal.span {x, y}).IsPrincipal]
variable {x y}
variable (R)
end IsBezout

theorem Finset.lhs_gcd_eq_sum_mul {α : Type*} [CommRing R] [IsBezout R] [NormalizedGCDMonoid R]
    (s : Finset α) (f : α → R) :
    ∃ g : α → R, s.gcd f = ∑ a ∈ s, f a * g a := by classical
  induction s using Finset.induction with
  | empty => simp
  | insert a s ha ih =>
    obtain ⟨x, y, hxy⟩ := IsBezout.gcd_eq_sum (f a) (s.gcd f)
    obtain ⟨u, hu⟩ := IsBezout.associated_gcd_gcd R (x := f a) (y := s.gcd f)
    rw [← hxy, add_mul, mul_comm x, mul_comm y] at hu
    obtain ⟨g, hg⟩ := ih
    refine ⟨Function.update (g · * (y * u)) a (x * u), ?_⟩
    rw [gcd_insert, sum_insert ha, ← hu, hg]
    simp only [Function.update_self, add_right_inj, sum_mul, mul_assoc]
    exact sum_congr rfl fun b hb ↦ congrArg (f b * ·)
      (Function.update_of_ne (show b ≠ a by grind) (x * u) (g · * (y * u))).symm

