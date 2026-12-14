import Mathlib.Data.Nat.Nth

open Finset
namespace Nat
variable (p : ℕ → Prop)
variable {p}
section Count
variable (p) [DecidablePred p]
variable {p}

theorem lhs_filter_range_nth_eq_insert {k : ℕ}
    (hlt : ∀ hf : (Set.ofPred p).Finite, k + 1 < #hf.toFinset) :
    {n ∈ range (nth p (k + 1)) | p n} = insert (nth p k) {n ∈ range (nth p k) | p n} := by
  refine (filter_range_nth_subset_insert p k).antisymm fun a ha => ?_
  simp only [mem_insert, mem_filter, mem_range] at ha ⊢
  have : nth p k < nth p (k + 1) := nth_lt_nth' k.lt_succ_self hlt
  rcases ha with (rfl | ⟨hlt, hpa⟩)
  · exact ⟨this, nth_mem _ fun hf => k.lt_succ_self.trans (hlt hf)⟩
  · exact ⟨hlt.trans this, hpa⟩

end Count
end Nat
