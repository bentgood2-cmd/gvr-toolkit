import Mathlib.Topology.Homotopy.Path

universe u v
variable {X : Type u} {Y : Type v} [TopologicalSpace X] [TopologicalSpace Y]
variable {x₀ x₁ x₂ x₃ : X}
noncomputable section
open unitInterval
namespace Path
namespace Homotopy
section
variable {p₀ p₁ : Path x₀ x₁}
end
section
variable {p₀ p₁ p₂ : Path x₀ x₁}
end
section
variable {p₀ q₀ : Path x₀ x₁} {p₁ q₁ : Path x₁ x₂}
end
end Homotopy
namespace Homotopic
attribute [local instance] Homotopic.setoid
namespace Quotient

theorem lhs_cast_rfl_rfl {x y : X} (γ : Homotopic.Quotient x y) : γ.cast rfl rfl = γ := by
  induction γ using Quotient.ind with | mk γ =>
  rfl

end Quotient
end Homotopic
end Path
end
