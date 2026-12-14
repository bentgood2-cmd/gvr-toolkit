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

theorem Equiv.lhs_inter_left {t₃ : TreeMap α β cmp} [TransCmp cmp]
    (equiv : t₁ ~m t₂) :
    (t₁ ∩ t₃).Equiv (t₂ ∩ t₃) := by
  constructor
  apply DTreeMap.Equiv.inter_left equiv.1

end Inter
end Std.TreeMap
