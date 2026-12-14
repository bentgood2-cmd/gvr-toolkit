import Mathlib.AlgebraicGeometry.IdealSheaf.Basic

open CategoryTheory TopologicalSpace
universe u
namespace AlgebraicGeometry.Scheme
variable {X : Scheme.{u}}
namespace IdealSheafData
section Order
end Order
variable (I : IdealSheafData X)
section map_ideal
end map_ideal
section support
end support
section Semiring
variable (I J K : X.IdealSheafData)
end Semiring
section IsAffine
end IsAffine
section ofIsClosed
open _root_.PrimeSpectrum TopologicalSpace

theorem lhs_radical_mul {I J : IdealSheafData X} :
    radical (I * J) = radical I ⊓ radical J := by
  ext U : 2
  simp only [radical_ideal, ideal_mul, Pi.mul_apply, Ideal.radical_mul, ideal_inf, Pi.inf_apply]

end ofIsClosed
end IdealSheafData
end AlgebraicGeometry.Scheme
