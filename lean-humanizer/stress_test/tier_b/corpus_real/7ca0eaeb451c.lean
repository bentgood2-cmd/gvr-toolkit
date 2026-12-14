import Mathlib.ModelTheory.Order

universe u v w w'
namespace FirstOrder
namespace Language
open FirstOrder Structure
variable {L : Language.{u, v}} {α : Type w} {M : Type w'} {n : ℕ}
namespace order
end order
section IsOrdered
variable [IsOrdered L]
variable (L)
variable [L.Structure M]
end IsOrdered
variable (L M)
variable {L M}
section order_to_structure
variable [IsOrdered L] [L.Structure M]
section LE
variable [LE M]
variable [L.OrderedStructure M]
variable (L M)
end LE
section Preorder
variable [Preorder M] [L.OrderedStructure M]

theorem Term.lhs_realize_lt {t₁ t₂ : L.Term (α ⊕ (Fin n))}
    {v : α → M} {xs : Fin n → M} :
    (t₁.lt t₂).Realize v xs ↔ t₁.realize (Sum.elim v xs) < t₂.realize (Sum.elim v xs) := by
  simp [Term.lt, lt_iff_le_not_ge]

end Preorder
end order_to_structure
end Language
end FirstOrder
