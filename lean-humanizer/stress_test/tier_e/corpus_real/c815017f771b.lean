import Mathlib.RingTheory.Ideal.Span

universe u
variable {α : Type u}
open Set Pointwise
namespace Ideal
section Semiring
variable [Semiring α] (I : Ideal α)

theorem lhs_span_one : span (1 : Set α) = ⊤ := by rw [← Set.singleton_one, span_singleton_one]

end Semiring
end Ideal
