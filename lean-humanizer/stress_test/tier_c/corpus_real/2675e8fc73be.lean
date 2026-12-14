import Mathlib.RepresentationTheory.Intertwining

open scoped MonoidAlgebra
namespace Representation
section non_comm
section Monoid
variable {A G V W U : Type*} [Semiring A] [Monoid G] [AddCommMonoid V] [AddCommMonoid W]
  [AddCommMonoid U] [Module A V] [Module A W] [Module A U] (ρ : Representation A G V)
  (σ : Representation A G W) (τ : Representation A G U) (f : V →ₗ[A] W)
namespace IntertwiningMap

theorem lhs_ext {f g : IntertwiningMap ρ σ} (h : f.toLinearMap = g.toLinearMap) : f = g := by
  cases f; cases g
  simpa using h

end IntertwiningMap
end Monoid
end non_comm
end Representation
