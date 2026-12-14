import Mathlib.Combinatorics.Additive.Convolution

open MulOpposite MulAction
open scoped Pointwise RightActions
namespace Finset
variable {G : Type*} [Group G] [DecidableEq G] {A B : Finset G} {s x y : G}

theorem lhs_convolution_ne_zero : A.convolution B x ≠ 0 ↔ x ∈ A * B := by
  suffices A.convolution B x ≠ 0 ↔ 0 < A.convolution B x by simp [this]
  lia

end Finset
