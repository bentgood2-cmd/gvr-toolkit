import Init.Data.Order.Ord

set_option autoImplicit false
set_option linter.missingDocs true
universe u
namespace Std
section Refl
namespace ReflCmp
end ReflCmp
end Refl
section Oriented
variable {α : Type u} {cmp : α → α → Ordering}
end Oriented
section Trans
variable {α : Type u} {cmp : α → α → Ordering}

theorem TransCmp.lhs_eq_trans [TransCmp cmp] {a b c : α} (hab : cmp a b = .eq)
    (hbc : cmp b c = .eq) : cmp a c = .eq := by
  apply Ordering.eq_eq_of_isLE_of_isLE_swap
  · exact TransCmp.isLE_trans (Ordering.isLE_of_eq_eq hab) (Ordering.isLE_of_eq_eq hbc)
  · rw [← OrientedCmp.eq_swap]
    exact TransCmp.isLE_trans (Ordering.isLE_of_eq_eq (OrientedCmp.eq_symm hbc))
      (Ordering.isLE_of_eq_eq (OrientedCmp.eq_symm hab))

end Trans
end Std
