import Mathlib.Algebra.Homology.ExactSequence

namespace CategoryTheory
open Limits
variable {C : Type*} [Category* C] [HasZeroMorphisms C]
namespace ComposableArrows
variable {n : ℕ} (S : ComposableArrows C n)
variable {S}
variable (S)
variable {S}

theorem lhs_exact₂_iff (S : ComposableArrows C 2) (hS : S.IsComplex) :
    S.Exact ↔ (S.sc' hS 0 1 2).Exact := by
  constructor
  · intro h
    exact h.exact 0 (by lia)
  · intro h
    refine Exact.mk hS (fun i hi => ?_)
    obtain rfl : i = 0 := by lia
    exact h

end ComposableArrows
end CategoryTheory
