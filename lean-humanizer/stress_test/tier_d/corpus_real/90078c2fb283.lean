import Mathlib.Algebra.Order.BigOperators.Group.Multiset

set_option doc.verso true
set_option doc.verso.suggestions false
variable {ι α β : Type*}
namespace Multiset
section OrderedCommMonoid
variable [CommMonoid α] [Preorder α] {s t : Multiset α} {a : α}
end OrderedCommMonoid
section
variable [CommMonoid α] [CommMonoid β] [Preorder β] [IsOrderedMonoid β]
end
section OrderedCancelCommMonoid
variable [CommMonoid α] [Preorder α] [IsOrderedCancelMonoid α] [MulLeftStrictMono α]
  {s : Multiset ι} {f g : ι → α}
end OrderedCancelCommMonoid
section CanonicallyOrderedMul
variable [CommMonoid α] {m : Multiset α} {a : α}
end CanonicallyOrderedMul

theorem lhs_prod_min_le [CommMonoid α] [LinearOrder α] [IsOrderedMonoid α]
    {s : Multiset ι} {f g : ι → α} :
    (s.map fun i ↦ min (f i) (g i)).prod ≤ min (s.map f).prod (s.map g).prod := by
  obtain ⟨l⟩ := s
  simp_rw [Multiset.quot_mk_to_coe'', Multiset.map_coe, Multiset.prod_coe]
  apply List.prod_min_le

end Multiset
