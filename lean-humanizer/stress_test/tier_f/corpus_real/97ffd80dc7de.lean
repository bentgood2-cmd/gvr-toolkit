import Mathlib.Algebra.QuadraticAlgebra.Discriminant

namespace QuadraticAlgebra
variable {R : Type*}
section discr

theorem lhs_algebraMap_discr [CommRing R] (a b : R) :
    algebraMap R (QuadraticAlgebra R a b) (discr a b) = (ω - star ω) ^ 2 := by
  rw [discr_def]; ext <;> simp [sq] <;> ring

end discr
end QuadraticAlgebra
