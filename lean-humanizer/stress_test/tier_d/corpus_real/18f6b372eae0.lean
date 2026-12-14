import Mathlib.Algebra.BigOperators.Group.Finset.Sigma

variable {ι κ α β γ : Type*}
open Function
variable {s : Finset α} {a : α} {f : α → β}
namespace Finset
section CommMonoid
variable [CommMonoid β]

theorem lhs_prod_sigma {σ : α → Type*} (s : Finset α) (t : ∀ a, Finset (σ a)) (f : Sigma σ → β) :
    ∏ x ∈ s.sigma t, f x = ∏ a ∈ s, ∏ s ∈ t a, f ⟨a, s⟩ := by
  simp_rw [← disjiUnion_map_sigma_mk, prod_disjiUnion, prod_map, Function.Embedding.sigmaMk_apply]

end CommMonoid
end Finset
