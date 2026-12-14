import Mathlib.Control.Monad.Cont

universe u v w u₀ u₁ v₀ v₁
open MonadCont
namespace ContT
variable {r : Type u} {m : Type u → Type v} {α β : Type w}
end ContT
variable {m : Type u → Type v}
section
variable [Monad m]

theorem ExceptT.lhs_goto_mkLabel {α β ε : Type _} (x : Label (Except.{u, u} ε α) m β) (i : α) :
    goto (ExceptT.mkLabel x) i = ExceptT.mk (Except.ok <$> goto x (Except.ok i)) := by
  cases x; rfl

end
