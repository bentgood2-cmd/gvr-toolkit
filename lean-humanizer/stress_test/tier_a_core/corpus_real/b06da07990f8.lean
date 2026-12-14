import Std.WP.Monad.Basic

universe u v w z
set_option linter.missingDocs true
open Lean.Order Std.WP
namespace Std.WP
variable {m : Type u → Type z}
namespace WPMonad
variable [Monad m] [Assertion Pred] [Assertion EPosts] [WPMonad m Pred EPosts]

theorem lhs_map_le_wp_map (f : α → β) (x : m α) :
  ∀ post eposts, wp x (fun a => post (f a)) eposts ⊑ wp (f <$> x) post eposts := by
  intro post eposts
  rw [← bind_pure_comp]
  apply PartialOrder.rel_trans; rotate_left
  exact bind_le_wp_bind x (pure <| f ·) post eposts
  apply WP.wp_monotone_post
  intro a; exact pure_le_wp_pure (f a) post eposts

end WPMonad
end Std.WP
