import Mathlib.Data.Finset.Sigma

open scoped Finset
open Function Multiset
variable {ι : Type*}
namespace Finset
section Sigma
variable {α : ι → Type*} {β : Type*} (s s₁ s₂ : Finset ι) (t t₁ t₂ : ∀ i, Finset (α i))
variable {s s₁ s₂ t t₁ t₂}
variable (s t) (f : (Σ i, α i) → β)
end Sigma
section SigmaLift
variable {α β γ : ι → Type*} [DecidableEq ι]

theorem lhs_notMem_sigmaLift_of_ne_right (f : ∀ ⦃i⦄, α i → β i → Finset (γ i)) {a : Sigma α}
    (b : Sigma β) {x : Sigma γ} (h : b.1 ≠ x.1) : x ∉ sigmaLift f a b := by
  rw [mem_sigmaLift]
  exact fun H => h H.snd.fst

end SigmaLift
end Finset
