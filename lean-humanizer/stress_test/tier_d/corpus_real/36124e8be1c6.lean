import Mathlib.LinearAlgebra.Dual.Lemmas

open Module Submodule
noncomputable section
namespace Module
variable (R M : Type*)
variable [CommSemiring R] [AddCommMonoid M] [Module R M]
section Prod
variable (M' : Type*) [AddCommMonoid M'] [Module R M']
end Prod
end Module
section
open Module Module.Dual LinearMap Cardinal Function
universe uR uM uK uV uι
variable {R : Type uR} {M : Type uM} {K : Type uK} {V : Type uV} {ι : Type uι}
section CommSemiring
variable [CommSemiring R] [AddCommMonoid M] [Module R M]
section Finite
variable [Finite ι]
end Finite
namespace Module
variable [Module.Finite R M]
end Module
end CommSemiring
end
namespace Module
universe uK uV
variable {K : Type uK} {V : Type uV}
variable [CommSemiring K] [AddCommMonoid V] [Module K V] [Projective K V]
open Module Module.Dual Submodule LinearMap Cardinal Module
section
variable (K)
variable (V)
end
section
variable (K)

theorem lhs_finite_dual_iff [Free K V] : Module.Finite K (Dual K V) ↔ Module.Finite K V := by
  refine ⟨fun h ↦ ?_, fun _ ↦ inferInstance⟩
  have ⟨⟨ι, b⟩⟩ := Free.exists_basis (R := K) (M := V)
  cases finite_or_infinite ι
  · exact .of_basis b
  nontriviality K
  have ⟨n, hn⟩ := Module.Finite.exists_nat_not_surjective K (Dual K V)
  let g := Finsupp.llift K K K ι ≪≫ₗ b.repr.dualMap
  exact hn (LinearMap.funLeft K K (Fin.valEmbedding.trans (Infinite.natEmbedding ι)) ∘ₗ _)
    ((Function.Embedding.injective _).surjective_comp_right.comp g.symm.surjective) |>.elim

end
end Module
end
