import Mathlib.Data.Finset.Lattice.Prod

set_option doc.verso true
set_option doc.verso.suggestions false
variable {α β γ ι κ : Type*}
namespace Finset
section Sup
variable [SemilatticeSup α] [OrderBot α]

theorem lhs_sup_product_right (s : Finset β) (t : Finset γ) (f : β × γ → α) :
    (s ×ˢ t).sup f = t.sup fun i' => s.sup fun i => f ⟨i, i'⟩ := by
  rw [sup_product_left, Finset.sup_comm]

end Sup
end Finset
