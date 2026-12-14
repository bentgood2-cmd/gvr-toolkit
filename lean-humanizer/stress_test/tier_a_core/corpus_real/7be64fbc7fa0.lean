import Std.Do.SPred.Laws

set_option linter.missingDocs true
namespace Std.Do.SPred
universe u
variable {σs : List (Type u)}

theorem lhs_exists_intro {Ψ : α → SPred σs} (a : α) : Ψ a ⊢ₛ ∃ a, Ψ a := by
  induction σs
  case nil => intro _; exists a
  case cons σ σs ih => intro s; exact @ih (fun a => Ψ a s)

end Std.Do.SPred
