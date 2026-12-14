import Std.Do.SPred.Laws

set_option linter.missingDocs true
namespace Std.Do.SPred
universe u
variable {σs : List (Type u)}

theorem lhs_exists_elim {Φ : α → SPred σs} {Q : SPred σs} (h : ∀ a, Φ a ⊢ₛ Q) : (∃ a, Φ a) ⊢ₛ Q := by
  induction σs
  case nil => intro ⟨a, ha⟩; exact h a ha
  case cons σ σs ih => intro s; exact ih (fun a => h a s)

end Std.Do.SPred
