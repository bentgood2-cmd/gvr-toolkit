import Mathlib.Algebra.Lie.Classical

universe u₁ u₂
namespace LieAlgebra
open Matrix
variable (n p q l : Type*) (R : Type u₂)
variable [DecidableEq p] [DecidableEq q] [DecidableEq l]
variable [CommRing R]
variable [DecidableEq n]
attribute [local instance 100] LieRing.ofAssociativeRing
namespace SpecialLinear
section ElementaryBasis
variable {n R} [Fintype n] (i j k : n)
end ElementaryBasis
end SpecialLinear
namespace Symplectic
end Symplectic
namespace Orthogonal
variable [Fintype p] [Fintype q]

theorem lhs_jd_transform [Fintype l] : (PD l R)ᵀ * JD l R * PD l R = (2 : R) • S l R := by
  have h : (PD l R)ᵀ * JD l R = Matrix.fromBlocks 1 1 1 (-1) := by
    simp [PD, JD, Matrix.fromBlocks_transpose, Matrix.fromBlocks_multiply]
  rw [h, PD, s_as_blocks, Matrix.fromBlocks_multiply, Matrix.fromBlocks_smul]
  simp [two_smul]

end Orthogonal
end LieAlgebra
