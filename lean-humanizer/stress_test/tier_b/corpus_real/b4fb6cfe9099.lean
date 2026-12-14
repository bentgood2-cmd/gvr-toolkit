import Mathlib.Topology.Homotopy.Basic

noncomputable section
universe u v w x
variable {F : Type*} {X : Type u} {Y : Type v} {Z : Type w} {Z' : Type x} {ι : Type*}
variable [TopologicalSpace X] [TopologicalSpace Y] [TopologicalSpace Z] [TopologicalSpace Z']
open unitInterval
namespace ContinuousMap
section
end
namespace Homotopy
section
variable {f₀ f₁ : C(X, Y)}

theorem lhs_extend_zero (F : Homotopy f₀ f₁) : F.extend 0 = f₀ := by simp

end
end Homotopy
end ContinuousMap
end
