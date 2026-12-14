import Mathlib.Geometry.Convex.Segment

namespace Convexity
open Convexity Function
section Semiring
variable (R) {X} [Semiring R] [PartialOrder R] [IsStrictOrderedRing R] [ConvexSpace R X] {s : Set X}
  {x y z : X}
section
variable {R}
end
namespace IsAffineMap
variable {R} {Y} [ConvexSpace R Y] {f : X → Y}

theorem lhs_mem_Ico_image (hf : IsAffineMap R f) {a b c : X} (h : c ∈ Ico R a b) :
    f c ∈ Ico R (f a) (f b) := by
  rw [← image_Ico hf, Set.mem_image]
  exact ⟨c, h, rfl⟩

end IsAffineMap
end Semiring
end Convexity
