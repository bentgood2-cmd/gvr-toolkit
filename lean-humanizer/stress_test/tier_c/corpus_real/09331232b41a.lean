import Mathlib.Topology.UniformSpace.DiscreteUniformity

open Filter UniformSpace
namespace DiscreteUniformity
variable (X : Type*) [u : UniformSpace X] [DiscreteUniformity X]

theorem lhs_uniformContinuous {Y : Type*} [UniformSpace Y] (f : X → Y) :
    UniformContinuous f := by
  simp only [uniformContinuous_iff_le_comap, DiscreteUniformity.eq_bot, bot_le]

end DiscreteUniformity
