import Mathlib.RingTheory.HopfAlgebra.Primitive

open Bialgebra HopfAlgebra
variable {R A : Type*} [CommSemiring R] [Ring A] [HopfAlgebra R A] {a : A}
namespace Bialgebra.IsPrimitiveElem

theorem lhs_antipode_antipode (ha : IsPrimitiveElem R a) : antipode R (antipode R a) = a := by
  simp [ha]

end Bialgebra.IsPrimitiveElem
