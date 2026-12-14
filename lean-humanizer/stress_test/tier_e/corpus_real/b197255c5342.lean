import Mathlib.Algebra.BigOperators.Expect

open Finset Function
open Fintype (card)
open scoped Pointwise
variable {ι κ K M N : Type*}
local notation a " /ℚ " q => (q : ℚ≥0)⁻¹ • a
namespace BigOperators
open Batteries.ExtendedBinder Lean Meta
open Lean Meta Parser.Term PrettyPrinter.Delaborator SubExpr
open Batteries.ExtendedBinder
end BigOperators
open scoped BigOperators
namespace Finset
section AddCommMonoid
variable [AddCommMonoid M] [Module ℚ≥0 M] [AddCommMonoid N] [Module ℚ≥0 N] {s t : Finset ι}
  {f g : ι → M} {p q : ι → Prop} [DecidablePred p] [DecidablePred q]
section DecidableEq
variable [DecidableEq ι]

theorem lhs_expect_dite_eq (i : ι) (f : ∀ j, i = j → M) :
    𝔼 j ∈ s, (if h : i = j then f j h else 0) = if i ∈ s then f i rfl /ℚ #s else 0 := by
  split_ifs <;> simp [expect, *]

end DecidableEq
end AddCommMonoid
end Finset
