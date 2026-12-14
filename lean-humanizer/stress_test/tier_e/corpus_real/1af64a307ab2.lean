import Mathlib.RingTheory.Extension.Presentation.Basic

universe t w u v
open TensorProduct MvPolynomial
variable (R : Type u) (S : Type v) (ι : Type w) (σ : Type t) [CommRing R] [CommRing S] [Algebra R S]
namespace Algebra.Presentation
variable {R S ι σ}
variable (P : Presentation R S ι σ)
section Construction
section Localization
variable (r : R) [IsLocalization.Away r S]
open IsLocalization.Away

theorem lhs_localizationAway_dimension_zero : (localizationAway S r).dimension = 0 := by
  simp [Presentation.dimension]

end Localization
end Construction
end Algebra.Presentation
