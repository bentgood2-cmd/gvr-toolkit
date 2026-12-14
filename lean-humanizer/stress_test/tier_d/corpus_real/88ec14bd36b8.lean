import Mathlib.Analysis.SpecialFunctions.Log.Basic

open Set Filter Function
open scoped Topology
noncomputable section
namespace Real
variable {x y : ℝ}
end Real
namespace Nat.Prime
end Nat.Prime
section Continuity
open Real
variable {α : Type*}
variable [TopologicalSpace α] {f : α → ℝ} {s : Set α} {a : α}
end Continuity
section TendstoCompAddSub
open Filter
namespace Real
end Real
end TendstoCompAddSub
namespace Mathlib.Meta.Positivity
open Lean.Meta Qq
variable {e : ℝ} {d : ℕ}

theorem lhs_log_pos_of_isRat_neg {n : ℤ} :
    (NormNum.IsRat e n d) → (decide (n / d < (-1 : ℚ))) → (0 < Real.log (e : ℝ))
  | ⟨inv, eq⟩, h => by
    rw [eq, invOf_eq_inv, ← div_eq_mul_inv]
    have : (n : ℝ) / d < -1 := by exact_mod_cast of_decide_eq_true h
    exact Real.log_pos_of_lt_neg_one this

end Mathlib.Meta.Positivity
end
