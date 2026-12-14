import Mathlib.Analysis.Matrix.Order

variable {𝕜 m n : Type*} [RCLike 𝕜]
open scoped ComplexOrder
open Matrix
namespace Matrix
section PartialOrder
open MatrixOrder
variable [Fintype n]
end PartialOrder
open scoped MatrixOrder
namespace PosSemidef
variable [Fintype n]
section sqrtDeprecated
variable [DecidableEq n] {A : Matrix n n 𝕜} (hA : PosSemidef A)
end sqrtDeprecated
end PosSemidef
section
variable [Fintype n]

theorem lhs_posSemidef_iff_isHermitian_and_spectrum_nonneg [DecidableEq n] {A : Matrix n n 𝕜} :
    A.PosSemidef ↔ A.IsHermitian ∧ spectrum 𝕜 A ⊆ {a : 𝕜 | 0 ≤ a} := by
  refine ⟨fun h => ⟨h.isHermitian, fun a => ?_⟩, fun ⟨h1, h2⟩ => ?_⟩
  · simp only [h.isHermitian.spectrum_eq_image_range, Set.mem_image, Set.mem_range,
      exists_exists_eq_and, Set.mem_ofPred_eq, forall_exists_index]
    rintro i rfl
    exact mod_cast h.eigenvalues_nonneg _
  · rw [h1.posSemidef_iff_eigenvalues_nonneg]
    intro i
    simpa [h1.spectrum_eq_image_range] using @h2 (h1.eigenvalues i)

end
end Matrix
