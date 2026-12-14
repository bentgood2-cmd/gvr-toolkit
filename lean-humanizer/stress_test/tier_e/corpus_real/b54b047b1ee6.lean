import Mathlib.Algebra.QuadraticAlgebra.IsQuadraticExtension

namespace QuadraticAlgebra
variable {R : Type*} [CommSemiring R] {a b : R}
end QuadraticAlgebra
namespace Algebra
open QuadraticAlgebra
variable {R A : Type*} [CommRing R] [StrongRankCondition R] [CommRing A] [Algebra R A]
  [IsQuadraticExtension R A]

theorem IsQuadraticExtension.lhs_exists_algEquiv_quadraticAlgebra :
    ∃ (a b : R), Nonempty (A ≃ₐ[R] QuadraticAlgebra R a b) := by
  have : Nontrivial A := Module.nontrivial_of_finrank_pos
    (by rw [IsQuadraticExtension.finrank_eq_two R A]; norm_num)
  obtain ⟨e, he⟩ := Module.Free.isUnimodular_one.exists_basis_zero_eq
    (IsQuadraticExtension.finrank_eq_two R A)
  refine ⟨-Algebra.norm R (e 1), Algebra.trace R A (e 1),
    ⟨(AlgEquiv.ofBijective (QuadraticAlgebra.lift ⟨(e 1), ?_⟩) ?_).symm⟩⟩
  · simpa [← sq, ← Algebra.algebraMap_eq_smul_one, neg_add_eq_sub]
      using IsQuadraticExtension.sq_eq_trace_smul_sub_norm R (e 1)
  · refine ⟨(lift_injective_iff _).mpr ?_, (lift_surjective_iff _).mpr ?_⟩
    · rw [show ![1, e 1] = e by ext i; fin_cases i <;> simp [he]]
      exact e.linearIndependent
    · rw [← Algebra.toSubmodule_eq_top, ← top_le_iff, ← e.span_eq, Submodule.span_le]
      simp [Set.range_subset_iff, he]

end Algebra
