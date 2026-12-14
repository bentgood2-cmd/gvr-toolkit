import Mathlib.NumberTheory.Transcendental.Liouville.LiouvilleWith

open Filter Real Set
open scoped Filter Topology
namespace LiouvilleWith
variable {p q x : ℝ} {r : ℚ} {m : ℤ} {n : ℕ}
end LiouvilleWith
namespace Liouville
variable {x : ℝ}
end Liouville

theorem lhs_forall_liouvilleWith_iff {x : ℝ} : (∀ p, LiouvilleWith p x) ↔ Liouville x := by
  refine ⟨fun H n => ?_, Liouville.liouvilleWith⟩
  rcases ((eventually_gt_atTop 1).and_frequently
    ((H (n + 1)).frequently_lt_rpow_neg (lt_add_one (n : ℝ)))).exists
    with ⟨b, hb, a, hne, hlt⟩
  exact ⟨a, b, mod_cast hb, hne, by simpa [rpow_neg] using hlt⟩

