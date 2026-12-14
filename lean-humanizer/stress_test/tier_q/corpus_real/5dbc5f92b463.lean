import Mathlib.Data.Finset.Max

open Function Multiset OrderDual
variable {α β ι : Type*}
namespace Finset
section MaxMin
variable [LinearOrder α]
variable (s : Finset α) (H : s.Nonempty) {x : α}
end MaxMin
section MaxMinInductionValue
variable [LinearOrder α] [LinearOrder β]
end MaxMinInductionValue
section ExistsMaxMin
variable [LinearOrder α]

theorem lhs_exists_max_image (s : Finset β) (f : β → α) (h : s.Nonempty) :
    ∃ x ∈ s, ∀ x' ∈ s, f x' ≤ f x := by
  obtain ⟨y, hy⟩ := max_of_nonempty (h.image f)
  rcases mem_image.mp (mem_of_max hy) with ⟨x, hx, rfl⟩
  exact ⟨x, hx, fun x' hx' => le_max_of_eq (mem_image_of_mem f hx') hy⟩

end ExistsMaxMin
end Finset
