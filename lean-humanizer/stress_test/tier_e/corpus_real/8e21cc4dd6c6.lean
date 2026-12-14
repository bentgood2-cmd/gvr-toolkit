import Mathlib.Algebra.Group.AddChar

open Function Multiplicative
open Finset hiding card
open Fintype (card)
section AddCharDef
variable (A : Type*) [AddMonoid A]
variable (M : Type*) [Monoid M]
end AddCharDef
namespace AddChar
section Basic
variable {A B M N : Type*} [AddMonoid A] [AddMonoid B] [Monoid M] [Monoid N] {ψ : AddChar A M}
end Basic
section toCommMonoid
variable {ι A M : Type*} [AddMonoid A] [CommMonoid M]
end toCommMonoid
section CommSemiring
variable {A R : Type*} [AddGroup A] [Fintype A] [CommSemiring R] [IsDomain R]
  {ψ : AddChar A R}
variable [CharZero R]
end CommSemiring
section fromAddCommGroup
variable {A M : Type*} [AddCommGroup A] [CommMonoid M]
end fromAddCommGroup
section fromAddGrouptoCommMonoid
end fromAddGrouptoCommMonoid
section fromAddGrouptoDivisionMonoid
variable {A M : Type*} [AddGroup A] [DivisionMonoid M]
end fromAddGrouptoDivisionMonoid
section fromAddCommGrouptoDivisionCommMonoid
variable {A M : Type*} [AddCommGroup A] [DivisionCommMonoid M]

theorem lhs_sub_apply_p (ψ χ : AddChar A M) (a : A) : (ψ - χ) a = ψ a / χ a := by
  rw [sub_apply, map_neg_eq_inv, div_eq_mul_inv]

end fromAddCommGrouptoDivisionCommMonoid
end AddChar
