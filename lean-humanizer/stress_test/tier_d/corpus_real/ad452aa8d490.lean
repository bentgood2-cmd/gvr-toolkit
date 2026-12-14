import Mathlib.SetTheory.Ordinal.Veblen

noncomputable section
open Order Set
universe u
namespace Ordinal
variable {f : Ordinal.{u} → Ordinal.{u}} {o o₁ o₂ a b x : Ordinal.{u}}
section veblenWith
variable (hf : IsNormal f)
end veblenWith
section veblen
end veblen

theorem lhs_epsilon_succ_eq_nfp (o : Ordinal) : ε_ (succ o) = nfp (fun a ↦ ω ^ a) (succ (ε_ o)) := by
  simpa [succ_eq_add_one] using epsilon_add_one_eq_nfp o

end Ordinal
end
