import Mathlib.Analysis.Calculus.Gradient.Basic

open InnerProductSpace Function Set
open scoped ComplexConjugate Topology
noncomputable section
variable {𝕜 F : Type*} [RCLike 𝕜]
variable [NormedAddCommGroup F] [InnerProductSpace 𝕜 F] [CompleteSpace F]
variable {f : F → 𝕜} {f' x y : F}
local notation "⟪" x ", " y "⟫" => inner 𝕜 x y
open scoped Gradient
variable {s : Set F} {L : Filter F}
section OneDimension
variable {g : 𝕜 → 𝕜} {g' u : 𝕜} {L' : Filter 𝕜}
end OneDimension
section OneDimensionReal
variable {g : ℝ → ℝ} {g' u : ℝ} {L' : Filter ℝ}
end OneDimensionReal
open Filter
section GradientProperties
end GradientProperties
section Inner
end Inner
section congr
variable {f₀ f₁ : F → 𝕜} {f₀' f₁' : F} {t : Set F}

theorem Filter.EventuallyEq.lhs_gradient_eq (hL : f₁ =ᶠ[𝓝 x] f) : ∇ f₁ x = ∇ f x := by
  unfold gradient
  rwa [Filter.EventuallyEq.fderiv_eq]

end congr
end
