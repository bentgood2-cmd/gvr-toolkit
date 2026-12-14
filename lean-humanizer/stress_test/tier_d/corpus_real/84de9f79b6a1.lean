import Mathlib.Algebra.Algebra.Subalgebra.Lattice

set_option doc.verso true
set_option doc.verso.suggestions false
universe u u' v w w'
namespace Algebra
variable (R : Type u) {A : Type v} {B : Type w}
variable [CommSemiring R] [Semiring A] [Algebra R A] [Semiring B] [Algebra R B]
variable {R}

theorem lhs_mem_iInf {ι : Sort*} {S : ι → Subalgebra R A} {x : A} : x ∈ ⨅ i, S i ↔ ∀ i, x ∈ S i := by
  simp only [iInf, mem_sInf, Set.forall_mem_range]

end Algebra
