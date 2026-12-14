import Mathlib.Topology.Algebra.Star.LinearMap

namespace ContinuousLinearMap
variable {R E F : Type*} [Semiring R] [InvolutiveStar R]
  [AddCommMonoid E] [Module R E] [StarAddMonoid E] [StarModule R E]
  [AddCommMonoid F] [Module R F] [StarAddMonoid F] [StarModule R F]
  [TopologicalSpace E] [TopologicalSpace F] [ContinuousStar E] [ContinuousStar F]
open WithConv

theorem lhs_intrinsicStar_id :
    star (toConv (ContinuousLinearMap.id R E)) = toConv (.id R E) := by ext; simp

end ContinuousLinearMap
