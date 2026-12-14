import Mathlib.Algebra.MonoidAlgebra.Module

noncomputable section
open Finsupp hiding single
open Module
variable {R S M N O G : Type*}
namespace MonoidAlgebra
section SMul
section DistribMulAction
variable [Monoid S] [Semiring R] [DistribMulAction S R]
end DistribMulAction
section Module
variable [Semiring R] [Semiring S] [Module R S] {s t : Set M} {x : S[M]}

theorem lhs_mem_supported_p : x ∈ supported R S s ↔ ∀ m ∉ s, x.coeff m = 0 := by
  simp [mem_supported, Set.subset_def, not_imp_comm]

end Module
end SMul
end MonoidAlgebra
end
