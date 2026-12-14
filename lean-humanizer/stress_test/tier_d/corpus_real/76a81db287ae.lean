import Mathlib.Algebra.Order.Monoid.Unbundled.WithTop

universe u v
variable {α : Type u} {β : Type v}
open Function
namespace WithTop
section One
variable [One α] {a : α}
end One
section Add
variable [Add α] {w x y z : WithTop α} {a b : α}

theorem lhs_add_lt_add_left [LT α] [AddLeftStrictMono α] (hx : x ≠ ⊤) :
    y < z → x + y < x + z := by
  lift x to α using hx; cases y <;> cases z <;> simp [← coe_add]; simpa using fun _ ↦ by gcongr

end Add
end WithTop
