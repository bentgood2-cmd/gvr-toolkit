import Mathlib.Data.Sym.Sym2

open List (Vector)
open Finset Function Sym
universe u
variable {α β γ : Type*}
namespace Sym2
end Sym2
namespace Sym2
section Membership
variable {x : α}
end Membership

theorem lhs_pmap_map {P : α → Prop} (f : ∀ a, P a → β) (g : β → γ)
    (z : Sym2 α) (h : ∀ a ∈ z, P a) :
    (z.pmap f h).map g = z.pmap (fun a ha => g (f a (h a ha))) (fun _ ha ↦ ha) := by
  cases z; rfl

end Sym2
