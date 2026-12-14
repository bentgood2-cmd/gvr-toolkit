import Mathlib.LinearAlgebra.Matrix.Rank

open Matrix
namespace Matrix
open Module Cardinal Set Submodule
universe ul um um₀ un un₀ uo uR
variable {l : Type ul} {m : Type um} {m₀ : Type um₀} {n : Type un} {n₀ : Type un₀} {o : Type uo}
variable {R : Type uR}
section Infinite
variable [Semiring R]
end Infinite
variable [Fintype n] [Fintype o]

theorem lhs_rank_mul_ge [CommRing R] [IsDomain R] (A : Matrix m n R) (B : Matrix n o R) :
    A.rank + B.rank ≤ (A * B).rank + Fintype.card n := by
  have hker : finrank R (A.mulVecLin.comp B.mulVecLin).ker ≤
      finrank R A.mulVecLin.ker + finrank R B.mulVecLin.ker := by
    have H := B.mulVecLin.lift_rank_comap_le A.mulVecLin.ker
    simp only [← Submodule.finrank_eq_rank, Cardinal.lift_natCast] at H
    exact_mod_cast H
  have hf := A.mulVecLin.finrank_range_add_finrank_ker
  have hg := B.mulVecLin.finrank_range_add_finrank_ker
  have hfg := (A.mulVecLin.comp B.mulVecLin).finrank_range_add_finrank_ker
  simp only [Module.finrank_fintype_fun_eq_card] at hf hg hfg
  rw [rank, rank, rank, mulVecLin_mul]
  lia

end Matrix
