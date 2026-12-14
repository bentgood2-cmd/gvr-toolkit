import Std.Data.DTreeMap.Internal.Balancing

set_option autoImplicit false
set_option linter.all true
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {δ : Type w} {m : Type w → Type w'}
namespace Std.DTreeMap.Internal.Impl
section
open Lean.Parser.Tactic
end

theorem lhs_balanceLErase_eq_balanceL_b {k : α} {v : β k} {l r : Impl α β} {hlb hrb hlr} :
    balanceLErase k v l r hlb hrb hlr = balanceL! k v l r := by
  fun_cases balanceL!
  all_goals dsimp only [balanceLErase]
  all_goals simp only [*]
  all_goals dsimp only [dreduceDIte, dreduceIte]
  all_goals contradiction

end Std.DTreeMap.Internal.Impl
