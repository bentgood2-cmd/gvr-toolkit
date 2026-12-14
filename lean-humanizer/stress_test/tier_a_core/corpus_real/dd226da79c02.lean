import Std.WP.Monad.Lemmas

set_option linter.missingDocs true
namespace Std.WP.WPMonad
open Lean.Order WPMonad
universe u v
section
variable {m : Type u → Type v} [Monad m] [Assertion Pred] [Assertion EPosts] [WPMonad m Pred EPosts]

theorem lhs_wp_tryCatchThe_apply_eq [MonadExceptOf ε m] (x : m α) (h : ε → m α) :
    wp (tryCatchThe ε x h : m α) post eposts =
      wp (MonadExceptOf.tryCatch x h : m α) post eposts := by
  rfl

end
end Std.WP.WPMonad
