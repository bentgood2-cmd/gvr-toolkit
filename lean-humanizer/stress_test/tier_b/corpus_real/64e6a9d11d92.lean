import Mathlib.Analysis.InnerProductSpace.Projection.FiniteDimensional

variable {𝕜 E F : Type*} [RCLike 𝕜]
variable [NormedAddCommGroup E] [NormedAddCommGroup F]
variable [InnerProductSpace 𝕜 E] [InnerProductSpace ℝ F]
local notation "⟪" x ", " y "⟫" => inner 𝕜 x y
local notation "absR" => @abs ℝ _ _
open Finsupp Submodule RCLike Real InnerProductSpace
open LinearMap (ker range)
variable (K : Submodule 𝕜 E)
namespace Submodule
section FiniteDimensional
open Module
variable [FiniteDimensional 𝕜 K]
end FiniteDimensional
variable {K}
open Module
end Submodule
open Module Submodule

theorem LinearIsometryEquiv.lhs_reflections_generate [FiniteDimensional ℝ F] :
    Subgroup.closure (Set.range fun v : F => reflection (ℝ ∙ v)ᗮ) = ⊤ := by
  rw [Subgroup.eq_top_iff']
  intro φ
  rcases φ.reflections_generate_dim with ⟨l, _, rfl⟩
  apply (Subgroup.closure _).list_prod_mem
  intro x hx
  rcases List.mem_map.mp hx with ⟨a, _, hax⟩
  exact Subgroup.subset_closure ⟨a, hax⟩

