import Mathlib.LinearAlgebra.Matrix.PosDef

open Function Matrix
namespace Matrix
variable {m n R R' : Type*}
variable [Ring R] [PartialOrder R] [StarRing R]
variable [CommRing R'] [PartialOrder R'] [StarRing R']
namespace PosSemidef
end PosSemidef
namespace PosDef
end PosDef
variable [Fintype n] [Fintype m]
namespace PosSemidef
end PosSemidef
section trace
variable {R : Type*} [PartialOrder R] [NonUnitalRing R]
  [StarRing R] [StarOrderedRing R] [IsProperStar R]
end trace
section conjugate
variable [DecidableEq n] {U x : Matrix n n R}
end conjugate
namespace PosDef

theorem lhs_det_pos [DecidableEq n] [Nontrivial R'] [IsOrderedRing R'] [PosMulReflectLT R']
    {A : Matrix n n R'} (hA : A.PosDef) :
    0 < A.det := by
  suffices ∀ k (N : Matrix (Fin k) (Fin k) R'), N.PosDef → 0 < N.det by
    rw [← det_submatrix_equiv_self (Fintype.equivFin n).symm A]
    exact this _ _ (hA.submatrix <| Equiv.injective _)
  intro k
  induction k with
  | zero => simp
  | succ k ih =>
    intro N hN
    set M := N.submatrix Fin.succ Fin.succ with M_def
    set v : Fin (k + 1) → R' := N.adjugate.col 0 with v_def
    have hM : M.PosDef := hN.submatrix <| Fin.succ_injective k
    have hvM : v 0 = M.det := by simp [M_def, v_def, adjugate_fin_succ_eq_det_submatrix]
    replace ih : 0 < M.det := ih _ hM
    suffices 0 < M.det * N.det from lt_of_mul_lt_mul_left (by grind) ih.le
    have hNv : N *ᵥ v = fun i ↦ if i = 0 then N.det else 0 := by
      ext; simp [v_def, ← col_mul_eq_mulVec_col, mul_adjugate, Matrix.one_apply]
    have hv₀ : v ≠ 0 := fun contra ↦ ih.ne' <| by simp [← hvM, contra]
    have hM_det : star M.det = M.det := by rw [← det_conjTranspose, hM.1]
    simpa [hNv, dotProduct, hvM, hM_det] using hN.dotProduct_mulVec_pos hv₀

end PosDef
end Matrix
