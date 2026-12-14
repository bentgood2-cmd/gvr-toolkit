import Mathlib.Algebra.MonoidAlgebra.MapDomain

open Function
open Finsupp hiding single mapDomain
variable {ι F R S T M N O : Type*}
namespace MonoidAlgebra
section Semiring
variable [Semiring R] [Semiring S] [Semiring T] {f : M → N} {a : M} {r : R}
section Mul
variable [Mul M] [Mul N] [Mul O] [FunLike F M N] [MulHomClass F M N]
end Mul
variable [Monoid M] [Monoid N] [Monoid O]
attribute [local ext high] ringHom_ext

theorem lhs_commRingEquiv_single_single (m : M) (n : N) (r : R) :
    commRingEquiv (single m <| single n r) = single n (single m r) := by simp [commRingEquiv]

end Semiring
end MonoidAlgebra
