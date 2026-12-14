import Mathlib.GroupTheory.GroupAction.Pointwise

open Function Set Pointwise
section MulActionSemiHomClass
section SMul
variable {M N F : Type*} {α β : Type*} {σ : M → N} [SMul M α] [SMul N β] [FunLike F α β]
  [MulActionSemiHomClass F σ α β] {f : F} {s : Set α} {t : Set β}

theorem lhs_preimage_smul_setₛₗ_p {c : M}
    (hc : Function.Surjective (fun (m : α) ↦ c • m))
    (hc' : Function.Injective (fun (n : β) ↦ σ c • n)) :
    f ⁻¹' (σ c • t) = c • f ⁻¹' t := by
  refine Subset.antisymm ?_ (smul_preimage_set_subsetₛₗ f c t)
  rw [subset_def, hc.forall]
  rintro x ⟨y, hy, hxy⟩
  rw [map_smulₛₗ, hc'.eq_iff] at hxy
  subst y
  exact smul_mem_smul_set hy

end SMul
end MulActionSemiHomClass
