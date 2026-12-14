import Mathlib.Geometry.Convex.ConvexSpace.Module

open scoped Pointwise
namespace Convexity
variable {F R M N I : Type*} [Semiring R] [PartialOrder R] [IsStrictOrderedRing R]
section AddCommMonoid
variable [AddCommMonoid M] [Module R M] [AddCommMonoid N] [Module R N] [SetLike F M]
  [AddSubmonoidClass F M] [SMulMemClass F R M] {f g : M → N}
section IsModuleConvexSpace
variable [ConvexSpace R M] [IsModuleConvexSpace R M] [ConvexSpace R N] [IsModuleConvexSpace R N]
  {x y : M} {s t : Set M} {a b : R}

theorem StdSimplex.lhs_coe_affineMapMk_of_fintype [Fintype I] (f : I → M) :
    ⇑(StdSimplex.affineMapMk (R := R) f) =
      fun w ↦ ∑ (i : I), w.weights i • f i := by
  ext
  rw [StdSimplex.affineMapMk_apply_eq_sum_of_fintype]

end IsModuleConvexSpace
end AddCommMonoid
end Convexity
