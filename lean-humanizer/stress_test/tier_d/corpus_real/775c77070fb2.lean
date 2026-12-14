import Mathlib.NumberTheory.NumberField.DirichletDensity

noncomputable section
open Filter IsDedekindDomain Set
open scoped Topology
namespace NumberField.Set
open NumberField
variable {K : Type*} [Field K] [NumberField K] (S : Set (HeightOneSpectrum (𝓞 K)))
variable {S}

theorem HasDirichletDensity.lhs_dirichletDensity_eq {δ : ℝ} (h : S.HasDirichletDensity δ) :
    S.dirichletDensity = δ := by
  rw [dirichletDensity, dite_eq_left ⟨δ, h⟩, tendsto_nhds_unique (Exists.choose_spec ⟨δ, h⟩) h]

end NumberField.Set
end
