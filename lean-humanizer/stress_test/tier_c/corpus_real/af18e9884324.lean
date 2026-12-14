import Mathlib.Dynamics.TopologicalEntropy.CoverEntropy

open Set UniformSpace
open SetRel hiding ball ball_mono ball_inter ball_iInter
open scoped Uniformity Finset
namespace Dynamics
variable {X : Type*} {T : X → X} {U V : SetRel X X} {n : ℕ} {F s : Set X} {m n : ℕ}
open ENNReal EReal ExpGrowth Filter

theorem IsDynCoverOf.lhs_coverEntropyEntourage_le_log_card_div (F_inv : MapsTo T F F) [U.IsSymm]
    (n_pos : n ≠ 0) {s : Finset X} (h : IsDynCoverOf T F U n s) :
    coverEntropyEntourage T F (U ○ U) ≤ log s.card / n := by
  apply (coverEntropyEntourage_le_log_coverMincard_div F_inv n_pos).trans
  apply monotone_div_right_of_nonneg n.cast_nonneg' (log_monotone _)
  exact mod_cast coverMincard_le_card h

end Dynamics
