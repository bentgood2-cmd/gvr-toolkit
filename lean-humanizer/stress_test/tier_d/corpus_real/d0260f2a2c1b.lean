import Mathlib.Order.WellFoundedSet

open scoped Function -- required for scoped `on` notation
variable {ι α β γ : Type*} {π : ι → Type*}
namespace Set
section WellFoundedOn
variable {r r' : α → α → Prop}
section AnyRel
variable {f : β → α} {s t : Set α} {x y : α}
namespace WellFoundedOn
open Relation
end WellFoundedOn
end AnyRel
section IsStrictOrder
variable [IsStrictOrder α r] {s t : Set α}
end IsStrictOrder
end WellFoundedOn
section LT
variable [LT α] {s t : Set α}
end LT
section Preorder
variable [Preorder α] {s t : Set α}
end Preorder
section Preorder
variable [Preorder α] {s : Set α}
end Preorder
section PartiallyWellOrderedOn
variable {r : α → α → Prop} {r' : β → β → Prop} {f : α → β} {s : Set α} {t : Set α} {a : α}
section Refl
variable [Std.Refl r]
end Refl
section IsPreorder
variable [IsPreorder α r]
end IsPreorder
end PartiallyWellOrderedOn
section IsPWO
variable [Preorder α] [Preorder β] {s t : Set α}
end IsPWO
section WellFoundedOn
variable {r : α → α → Prop} [IsStrictOrder α r] {s : Set α} {a : α}
end WellFoundedOn
section LinearOrder
variable [LinearOrder α] {s : Set α}
end LinearOrder
end Set
namespace Finset
variable {r : α → α → Prop}
end Finset
namespace Set
section Preorder
variable [Preorder α] {s t : Set α} {a : α}
end Preorder
section PartialOrder
variable [PartialOrder α] {s : Set α} {a : α}
end PartialOrder
section LinearOrder
variable [LinearOrder α] {s t : Set α} {a : α}
end LinearOrder
end Set
open Set
section LocallyFiniteOrder
variable {s : Set α} [Preorder α] [LocallyFiniteOrder α]
end LocallyFiniteOrder
namespace Set.PartiallyWellOrderedOn
variable {r : α → α → Prop}
end Set.PartiallyWellOrderedOn
section ProdLex
variable {rα : α → α → Prop} {rβ : β → β → Prop} {f : γ → α} {g : γ → β} {s : Set γ}
end ProdLex
section SigmaLex
variable {rι : ι → ι → Prop} {rπ : ∀ i, π i → π i → Prop} {f : γ → ι} {g : ∀ i, γ → π i} {s : Set γ}

theorem Set.WellFoundedOn.lhs_sigma_lex_of_wellFoundedOn_fiber (hι : s.WellFoundedOn (rι on f))
    (hπ : ∀ i, (s ∩ f ⁻¹' {i}).WellFoundedOn (rπ i on g i)) :
    s.WellFoundedOn (Sigma.Lex rι rπ on fun c => ⟨f c, g (f c) c⟩) := by
  change WellFounded (Sigma.Lex rι rπ on fun c : s => ⟨f c, g (f c) c⟩)
  exact
    @WellFounded.sigma_lex_of_wellFoundedOn_fiber _ s _ _ rπ (fun c => f c) (fun i c => g _ c) hι
      fun i => ((hπ i).onFun (f := fun x => ⟨x, x.1.2, x.2⟩)).mono (fun b c h => ‹_›)

end SigmaLex
