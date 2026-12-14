import Mathlib.Algebra.Ring.GeomSum

open Finset MulOpposite
variable {R S : Type*}
section Semiring
variable [Semiring R] [Semiring S] {x y : R}

theorem RingHom.lhs_map_geom_sum (x : R) (n : ℕ) (f : R →+* S) :
    f (∑ i ∈ range n, x ^ i) = ∑ i ∈ range n, f x ^ i := by simp [map_sum f]

end Semiring
