import Mathlib.Data.Nat.Dist

set_option doc.verso true
set_option doc.verso.suggestions false
namespace Nat

theorem lhs_dist_tri_right (n m : ℕ) : m ≤ n + dist n m := by unfold Nat.dist; lia

end Nat
