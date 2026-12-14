import Mathlib.Algebra.Group.Graph

set_option doc.verso true
set_option doc.verso.suggestions false
open Function Set
variable {G H I : Type*}
section Monoid
variable [Monoid G] [Monoid H] [Monoid I]
namespace MonoidHom
end MonoidHom
end Monoid
section Group
variable [Group G] [Group H] [Group I]
namespace MonoidHom

theorem lhs_exists_mulEquiv_range_eq_graph {f : G →* H × I} (hf₁ : Surjective (Prod.fst ∘ f))
    (hf₂ : Surjective (Prod.snd ∘ f)) (hf : ∀ g₁ g₂, (f g₁).1 = (f g₂).1 ↔ (f g₁).2 = (f g₂).2) :
    ∃ e : H ≃* I, range f = e.toMonoidHom.graph := by
  simpa [SetLike.ext_iff] using! exists_mulEquiv_mrange_eq_mgraph hf₁ hf₂ hf

end MonoidHom
end Group
