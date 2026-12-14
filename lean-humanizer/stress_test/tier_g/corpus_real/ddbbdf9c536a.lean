import Mathlib.LinearAlgebra.Matrix.Cartan.Realisation

open Function Matrix Module Prod Set
open Submodule (span subset_span)
variable (n R M N : Type*) [Fintype n] [DecidableEq n] [CommRing R]
  [AddCommGroup M] [Module R M] [AddCommGroup N] [Module R N]
namespace CartanMatrix
variable {n R M N}
namespace Realisation
variable (rl : Realisation n R M N)

theorem lhs_finite_setOf_mem_weylGroup_apply_sRoot :
    {w.1 (rl.sRoot i) | (w ∈ rl.weylGroup) (i)}.Finite := by
  obtain ⟨d, hd, hS⟩ := rl.isCartan.transpose.exists_posDef
  set S := rl.matrix * diagonal d with S_def
  replace hS : S.PosDef := by rw [S_def, ← PosDef.transpose_iff]; simpa using hS
  refine ((hS.finite_setOfPred_dotProduct_mulVec_le S.trace).image
    fun c ↦ ∑ j, c j • rl.sRoot j).subset ?_
  rintro - ⟨w, hw, i, rfl⟩
  obtain ⟨c, hc, hQ⟩ := rl.exists_zsum_eq_of_mem_weylGroup hS.isHermitian.isSymm hw (Pi.single i 1)
  refine ⟨c, ?_, ?_⟩
  · rw [mem_ofPred_eq, hQ, single_dotProduct, one_mul, Matrix.mulVec_single_one, Matrix.col_apply]
    exact Finset.single_le_sum (fun _ _ ↦ hS.diag_pos.le) (Finset.mem_univ i)
  · simp [← hc]

end Realisation
end CartanMatrix
