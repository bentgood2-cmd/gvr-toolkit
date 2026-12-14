import Std.Data.DTreeMap.Internal.Balancing

set_option autoImplicit false
set_option linter.all true
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {δ : Type w} {m : Type w → Type w'}
namespace Std.DTreeMap.Internal.Impl
section
open Lean.Parser.Tactic
end

theorem lhs_balanceL_eq_balanceLErase {k : α} {v : β k} {l r : Impl α β} {hlb hrb hlr} :
    balanceL k v l r hlb hrb hlr = balanceLErase k v l r hlb hrb hlr.erase := by
  fun_cases balanceL
  all_goals dsimp only [balanceLErase]
  all_goals simp only [↓reduceDIte, ↓reduceIte, *]

end Std.DTreeMap.Internal.Impl
