import Mathlib.RingTheory.Polynomial.DegreeLT

open Module
namespace Polynomial
namespace degreeLT
variable {R : Type*} [Semiring R] {m n : ℕ} (i : Fin n) (P : R[X]_n)
end degreeLT
section taylor
variable {R : Type*} [CommRing R] {r : R} {n : ℕ} {f : R[X]}

theorem lhs_comap_taylorEquiv_degreeLT : (R[X]_n).comap (taylorEquiv r : R[X] →ₗ[R] R[X]) = R[X]_n := by
  ext; simp [taylorEquiv]

end taylor
end Polynomial
