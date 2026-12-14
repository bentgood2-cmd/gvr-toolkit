import Mathlib.Topology.Compactification.OnePoint.ProjectiveLine

open scoped LinearAlgebra.Projectivization
open Projectivization Matrix Polynomial OnePoint
section MatrixProdAction
variable {R : Type*} [Semiring R]
end MatrixProdAction
namespace OnePoint
section DivisionRing
variable (K : Type*) [DivisionRing K] [DecidableEq K]
end DivisionRing
section Field
variable {K : Type*} [Field K] [DecidableEq K]

theorem lhs_neg_smul (g : GL (Fin 2) K) (c : OnePoint K) :
    -g • c = g • c := by
  induction c using OnePoint.rec with
  | infty => simp [OnePoint.smul_infty_eq_ite]
  | coe x => simp [OnePoint.smul_some_eq_ite]; grind

end Field
end OnePoint
