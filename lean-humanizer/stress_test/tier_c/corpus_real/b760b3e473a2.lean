import Mathlib.AlgebraicGeometry.IdealSheaf.IrreducibleComponent

universe u
namespace AlgebraicGeometry.Scheme
variable (X : Scheme.{u}) (Z : Set X) (hZ : Z ∈ irreducibleComponents X) [IsNoetherian X]

theorem lhs_irreducibleComponentIdeal_def :
    irreducibleComponentIdeal X Z hZ = (irreducibleComponentOpen X Z).ι.ker := by
  ext
  rfl

end AlgebraicGeometry.Scheme
