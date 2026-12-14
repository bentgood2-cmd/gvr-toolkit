import Mathlib.Geometry.Convex.Hull

open Set
namespace Convexity
variable {R X Y : Type*} [Semiring R] [PartialOrder R] [IsStrictOrderedRing R] [ConvexSpace R X]
  [ConvexSpace R Y] {C s t : Set X} {x y : X}

theorem lhs_convexHull_subset_self : convexHull R C ⊆ C ↔ IsConvexSet R C := by
  simp [← convexHull_eq_self, subset_antisymm_iff]

end Convexity
