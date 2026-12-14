import Mathlib.NumberTheory.Padics.PadicNumbers

open WithZero
noncomputable section
open Nat padicNorm CauSeq CauSeq.Completion Metric
namespace PadicSeq
section
variable {p : ℕ} [Fact p.Prime]
end
section Embedding
open CauSeq
variable {p : ℕ} [Fact p.Prime]
end Embedding
section Valuation
open CauSeq
variable {p : ℕ} [Fact p.Prime]
end Valuation
end PadicSeq
namespace PadicSeq
section Embedding
open CauSeq
variable {p : ℕ} [hp : Fact p.Prime]
end Embedding
end PadicSeq
namespace Padic
section Completion
variable {p : ℕ} [Fact p.Prime]
variable (p)
end Completion
end Padic
namespace padicNormE
section Embedding
open PadicSeq
variable {p : ℕ} [Fact p.Prime]

theorem lhs_defn (f : PadicSeq p) {ε : ℚ} (hε : 0 < ε) :
    ∃ N, ∀ i ≥ N, padicNormE (Padic.mk f - f i : ℚ_[p]) < ε := by
  dsimp [padicNormE]
  -- `change ∃ N, ∀ i ≥ N, (f - const _ (f i)).norm < ε` also works, but is very slow
  suffices hyp : ∃ N, ∀ i ≥ N, (f - const _ (f i)).norm < ε by convert hyp; rfl
  by_contra! h
  obtain ⟨N, hN⟩ := cauchy₂ f hε
  rcases h N with ⟨i, hi, hge⟩
  have hne : ¬f - const (padicNorm p) (f i) ≈ 0 := fun h ↦ by
    rw [PadicSeq.norm, dite_eq_left h] at hge
    exact not_lt_of_ge hge hε
  unfold PadicSeq.norm at hge; split_ifs at hge
  apply not_le_of_gt _ hge
  cases _root_.le_total N (stationaryPoint hne) with
  | inl hgen =>
    exact hN _ hgen _ hi
  | inr hngen =>
    have := stationaryPoint_spec hne le_rfl hngen
    rw [← this]
    exact hN _ le_rfl _ hi

end Embedding
end padicNormE
end
