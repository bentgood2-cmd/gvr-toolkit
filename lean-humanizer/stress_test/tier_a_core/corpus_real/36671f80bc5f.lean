import Std.Data.TreeSet.Lemmas

set_option linter.missingDocs true
set_option autoImplicit false
universe u v w w'
namespace Std.TreeSet
variable {α : Type u} {cmp : α → α → Ordering} {t : TreeSet α cmp}
section Union
variable (t₁ t₂ : TreeSet α cmp)
variable {t₁ t₂}
end Union
section Inter
variable {t₁ t₂ : TreeSet α cmp}
end Inter
section
variable {m₁ m₂ : TreeSet α cmp}
end
section Diff
variable {t₁ t₂ : TreeSet α cmp}

theorem Equiv.lhs_diff_right {t₃ : TreeSet α cmp} [TransCmp cmp]
    (equiv : t₂ ~m t₃) :
    (t₁ \ t₂).Equiv (t₁ \ t₃) := by
  constructor
  apply TreeMap.Equiv.diff_right equiv.1

end Diff
end Std.TreeSet
