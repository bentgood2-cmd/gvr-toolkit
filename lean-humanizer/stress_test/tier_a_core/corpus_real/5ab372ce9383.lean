import Std.Data.ExtTreeMap.Lemmas

set_option linter.missingDocs true
set_option autoImplicit false
universe u v w w'
namespace Std.ExtTreeMap
variable {α : Type u} {β : Type v} {γ : Type w} {δ : Type w'} {cmp : α → α → Ordering} {t : ExtTreeMap α β cmp}

theorem lhs_ext {t t' : ExtTreeMap α β cmp} : t.inner = t'.inner → t = t' := by
  cases t; cases t'; rintro rfl; rfl

end Std.ExtTreeMap
