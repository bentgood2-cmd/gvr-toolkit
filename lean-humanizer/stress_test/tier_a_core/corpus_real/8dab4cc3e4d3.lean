import Std.Data.TreeMap.Lemmas

set_option linter.missingDocs true
set_option autoImplicit false
universe u v w w'
namespace Std.TreeMap
variable {α : Type u} {β : Type v} {γ : Type w} {δ : Type w} {cmp : α → α → Ordering} {t : TreeMap α β cmp}
section monadic
variable {δ : Type w} {m : Type w → Type w'}
end monadic
section Unit
variable {t : TreeMap α Unit cmp}
end Unit
section Union
variable (t₁ t₂ : TreeMap α β cmp)
variable {t₁ t₂}
end Union
section Inter
variable {t₁ t₂ : TreeMap α β cmp}
end Inter
section
variable {β : Type v} {m₁ m₂ : TreeMap α β cmp} [BEq β]
end
section Diff
variable {t₁ t₂ : TreeMap α β cmp}

theorem Equiv.lhs_diff_congr {t₃ t₄ : TreeMap α β cmp} [TransCmp cmp]
    (equiv₁ : t₁ ~m t₃) (equiv₂ : t₂ ~m t₄) :
    (t₁ \ t₂).Equiv (t₃ \ t₄) := by
  constructor
  apply DTreeMap.Equiv.diff_congr equiv₁.1 equiv₂.1

end Diff
end Std.TreeMap
