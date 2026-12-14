import Mathlib.LinearAlgebra.Dimension.FreeAndStrongRankCondition

open Cardinal Module Module Set Submodule
universe u v
section Module
variable {K : Type u} {V : Type v} [Ring K] [StrongRankCondition K] [AddCommGroup V] [Module K V]
end Module
namespace Subalgebra
variable {F E : Type*} [CommRing F] [StrongRankCondition F] [Ring E] [Algebra F E]
  {S : Subalgebra F E}

theorem _root_.Algebra.lhs_finrank_eq_one_iff_bijective_algebraMap [Module.Free F E] :
    Module.finrank F E = 1 ↔ Function.Bijective (algebraMap F E) := by
  refine ⟨?_, Module.finrank_of_bijective_algebraMap⟩
  nontriviality E
  refine fun h ↦ ⟨FaithfulSMul.algebraMap_injective F E, ?_⟩
  rwa [Algebra.surjective_algebraMap_iff, eq_comm, Subalgebra.bot_eq_top_iff_finrank_eq_one]

end Subalgebra
