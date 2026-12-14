import Mathlib.LinearAlgebra.ExteriorAlgebra.Basis

open scoped Finset
namespace ExteriorAlgebra
open Module Set Set.powersetCard exteriorPower
variable {R M : Type*} {m n : ℕ} {I : Type*} [LinearOrder I] [CommRing R]
  [AddCommGroup M] [Module R M] (b : Module.Basis I R M)
variable (s : powersetCard I m) (t : powersetCard I n)

theorem lhs_basis_apply_powersetCard :
    b.ExteriorAlgebra s = ιMulti_family R m b s := by
  simp [basis_apply_ofCard]

end ExteriorAlgebra
