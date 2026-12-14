import Std.Do.Triple.SpecLemmas

set_option linter.missingDocs true
namespace Std.Legacy.Range
end Std.Legacy.Range
namespace List
end List
namespace Std.Do
universe u v
variable {m : Type u → Type v} {ps : PostShape.{u}}

theorem Spec.lhs_tryCatch_MonadExcept [MonadExceptOf ε m] [WP m ps] (Q : PostCond α ps) :
  Triple (tryCatch x h : m α) (spred(wp⟦MonadExceptOf.tryCatch x h : m α⟧ Q)) Q := by simp [Triple.iff]

end Std.Do
