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
end Embedding
end padicNormE
namespace Padic
section Complete
open PadicSeq Padic
variable {p : ℕ} [Fact p.Prime] (f : CauSeq _ (@padicNormE p _))
end Complete
section NormedSpace
variable (p : ℕ) [Fact p.Prime]
end NormedSpace
end Padic
namespace Padic
variable {p : ℕ} [hp : Fact p.Prime]
section NormedSpace

theorem lhs_add_eq_max_of_ne {q r : ℚ_[p]} (h : ‖q‖ ≠ ‖r‖) : ‖q + r‖ = max ‖q‖ ‖r‖ := by
  dsimp [norm] at h ⊢
  have : padicNormE q ≠ padicNormE r := mod_cast h
  exact mod_cast padicNormE.add_eq_max_of_ne' this

end NormedSpace
end Padic
end
