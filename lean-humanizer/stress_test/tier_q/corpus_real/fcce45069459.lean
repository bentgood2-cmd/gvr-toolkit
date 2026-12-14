import Mathlib.Logic.Equiv.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v w z
open Function
variable {α α₁ α₂ β β₁ β₂ γ : Sort*}
namespace Equiv
section subtypeCongr
variable {ε : Type*} {p : ε → Prop} [DecidablePred p]
variable (ep ep' : Perm { a // p a }) (en en' : Perm { a // ¬p a })
end subtypeCongr
section subtypePreimage
variable (p : α → Prop) [DecidablePred p] (x₀ : { a // p a } → β)
end subtypePreimage
section
end
section prodCongr
variable (e : α₁ → β₁ ≃ β₂)
end prodCongr
section
open Sum
end
section
open Sum Nat
end
section
open Subtype
section
attribute [local simp] Trans.trans sigmaAssoc subtypeEquiv subtypeSigmaEquiv uniqueSigma
  eqRec_eq_cast
end
end
section subtypeEquivCodomain
variable {X Y : Sort*} [DecidableEq X] {x : X}
end subtypeEquivCodomain
section
variable {α' β' : Type*} (e : Perm α') {p : β' → Prop} [DecidablePred p] (f : α' ≃ Subtype p)

theorem Perm.lhs_extendDomain_apply_subtype {b : β'} (h : p b) :
    e.extendDomain f b = f (e (f.symm ⟨b, h⟩)) := by
  simp [Perm.extendDomain, h]

end
end Equiv
