import Std.Do.Triple.SpecLemmas

set_option linter.missingDocs true
namespace Std.Legacy.Range
end Std.Legacy.Range
namespace List
end List
namespace Std.Do
universe u v
variable {m : Type u → Type v} {ps : PostShape.{u}}

theorem Spec.lhs_map_p [Monad m] [WPMonad m ps] {α β} {x : m α} {f : α → β} {Q : PostCond β ps}
    (h : Triple x P (fun a => Q.1 (f a), Q.2)) :
    Triple (f <$> x) P Q := by
  apply Triple.iff.mpr
  rw [WPMonad.wp_map]
  apply h.entails_wp_of_post
  simp

end Std.Do
