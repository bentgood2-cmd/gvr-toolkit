import Mathlib.Logic.Function.FiberPartition

variable {X Y Z : Type*}
namespace Function
namespace Fiber

theorem lhs_fiber_nonempty (f : Y → Z) (a : Fiber f) : Set.Nonempty a.val := by
  refine ⟨preimage f a, ?_⟩
  rw [mem_iff_eq_image, ← map_preimage_eq_image]

end Fiber
end Function
