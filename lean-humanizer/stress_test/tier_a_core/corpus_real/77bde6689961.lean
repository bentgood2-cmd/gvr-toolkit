import Std.Data.DTreeMap.Internal.Model

set_option autoImplicit false
set_option linter.all true
universe u v w
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {δ : Type w}
namespace Std.DTreeMap.Internal
open Std.Internal (IsStrictCut)
namespace Impl

theorem getEntryLE.match_1.lhs_congr {α : Sort u} {o o' : Ordering}
    {lt : o = .lt → α} {eq : o = .eq → α} {gt : o = .gt → α}
    {lt' : o' = .lt → α} {eq' : o' = .eq → α} {gt' : o' = .gt → α}
    (ho : o = o')
    (hlt : ∀ h, lt (ho.trans h) = lt' h)
    (heq : ∀ h, eq (ho.trans h) = eq' h)
    (hgt : ∀ h, gt (ho.trans h) = gt' h) :
    getEntryLE.match_1 (fun _ => α) o gt eq lt = getEntryLE.match_1 (fun _ => α) o' gt' eq' lt' := by
  induction ho; induction funext hlt; induction funext heq; induction funext hgt
  rfl

end Impl
end Std.DTreeMap.Internal
