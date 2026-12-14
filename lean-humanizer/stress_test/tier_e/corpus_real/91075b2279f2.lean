import Mathlib.Order.Hom.Set

open OrderDual Set
variable {α β γ : Type*}
namespace Set

theorem MapsTo.lhs_sumElim {f : α → γ} {g : β → γ} {s : Set α × Set β} {t : Set γ}
    (hf : Set.MapsTo f s.1 t) (hg : Set.MapsTo g s.2 t) :
    Set.MapsTo (Sum.elim f g) (Set.sumEquiv.symm s) t := by
  rintro (a | b) <;> aesop

end Set
