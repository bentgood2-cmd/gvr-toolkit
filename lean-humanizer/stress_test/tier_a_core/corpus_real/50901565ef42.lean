import Std.Do.WP.SimpLemmas

set_option linter.missingDocs true
namespace Std.Do.WP
open WPMonad
universe u v
variable {m : Type u → Type v} {ps : PostShape.{u}}
section MonadLift

theorem lhs_monadLift_StateT [Monad m] [WPMonad m ps] (x : m α) (Q : PostCond α (.arg σ ps)) :
  wp⟦MonadLift.monadLift x : StateT σ m α⟧ Q = fun s => wp⟦x⟧ (fun a => Q.1 a s, Q.2) := by simp [wp, MonadLift.monadLift]

end MonadLift
end Std.Do.WP
