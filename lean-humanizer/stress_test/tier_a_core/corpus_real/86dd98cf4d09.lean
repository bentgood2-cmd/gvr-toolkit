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
end Diff
section monadic
variable {δ : Type w} {m : Type w → Type w'}
end monadic
section Min
end Min
section Max

theorem lhs_max_q_eq_back_q_toArray [TransCmp cmp] :
    t.max? = t.toArray.back? := by
  rw [max?_eq_getLast?_toList, ← Array.getLast?_toList, toList_toArray]

end Max
end Std.TreeSet
