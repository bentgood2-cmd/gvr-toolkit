import Mathlib.Geometry.Convex.ConvexSpace.AffineMapCone

namespace Convexity.ConvexSpace
variable {R : Type*} [PartialOrder R] [Semiring R] [IsStrictOrderedRing R]
  {Y Z : Type*} [ConvexSpace R Y] [ConvexSpace R Z]

theorem AffineMap.lhs_cone_comp {n : ℕ} (φ : ConvexSpace.AffineMap R Y Z)
    (ψ : ConvexSpace.AffineMap R (StdSimplex R (Fin (n + 1))) Y) (y : Y) :
    (φ.comp ψ).cone (φ y) = φ.comp (ψ.cone y) := by
  ext i
  obtain rfl | ⟨i, rfl⟩ := i.eq_zero_or_eq_succ <;> simp

end Convexity.ConvexSpace
