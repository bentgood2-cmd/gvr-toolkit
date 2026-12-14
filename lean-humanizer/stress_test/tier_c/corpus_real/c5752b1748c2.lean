import Mathlib.Order.InitialSeg

universe u
variable {α β γ : Type*} {r : α → α → Prop} {s : β → β → Prop} {t : γ → γ → Prop}
open Function
namespace InitialSeg
end InitialSeg
open scoped InitialSeg
namespace PrincipalSeg

theorem lhs_top_eq [IsWellOrder γ t] (e : r ≃r s) (f : r ≺i t) (g : s ≺i t) : f.top = g.top := by
  rw [Subsingleton.elim f (PrincipalSeg.relIsoTrans e g)]; rfl

end PrincipalSeg
