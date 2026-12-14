import Mathlib.Geometry.Manifold.VectorBundle.CovariantDerivative.LeviCivita

open Bundle FiberBundle Function NormedSpace VectorField
open scoped Manifold ContDiff
section funpropsetup
end funpropsetup
section ext
open scoped RealInnerProductSpace
section
variable
  {EB : Type*} [NormedAddCommGroup EB] [NormedSpace ℝ EB]
  {HB : Type*} [TopologicalSpace HB] {IB : ModelWithCorners ℝ EB HB}
  {B : Type*} [TopologicalSpace B] [ChartedSpace HB B]
  {F : Type*} [NormedAddCommGroup F] [NormedSpace ℝ F]
  {E : B → Type*} [TopologicalSpace (TotalSpace F E)] [∀ x, NormedAddCommGroup (E x)]
  [∀ x, InnerProductSpace ℝ (E x)] [FiberBundle F E]

theorem lhs_injective_inner_contMDiffAt_section (n : ℕ∞ω) (x : B) :
    Function.Injective
      (fun X₀ : E x ↦
        fun (Z : Π x, E x) (_ : CMDiffAt n (T% Z) x) ↦ (⟪X₀, Z x⟫)) := by
  intro X₀ Y₀ h
  suffices ⟪X₀, X₀ - Y₀⟫ = ⟪Y₀, X₀ - Y₀⟫ by
    rw [← sub_eq_zero, ← inner_self_eq_zero (𝕜 := ℝ), inner_sub_left, sub_eq_zero]
    exact this
  simpa using congr($h _ (contMDiffAt_extend _ _ (X₀ - Y₀)))

end
end ext
