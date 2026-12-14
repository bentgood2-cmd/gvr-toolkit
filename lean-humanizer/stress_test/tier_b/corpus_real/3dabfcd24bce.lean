import Mathlib.LinearAlgebra.Matrix.Determinant.Bird.Defs

namespace BirdDet
variable {R : Type*} [CommRing R]

theorem lhs_birdDet_succ (k : ℕ) (A : Array R) :
    birdDet (k + 1) A =
      (-1 : R) ^ k * (stepEntry (k + 1) A)^[k] (BirdDet.get (k + 1) A) 0 0 := by
  rw [birdDet]

end BirdDet
