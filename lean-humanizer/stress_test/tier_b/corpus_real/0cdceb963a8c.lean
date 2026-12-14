import Mathlib.Combinatorics.Matroid.Basic

open Set
attribute [local ext] Matroid
namespace Matroid
variable {α : Type*} {M : Matroid α}
section exchange
namespace ExchangeProperty
variable {IsBase : Set α → Prop} {B B' : Set α}
variable {B₁ B₂ : Set α}
end ExchangeProperty
end exchange
section aesop
set_option backward.privateInPublic true
variable {X Y : Set α} {e : α}
end aesop
section IsBase
variable {B B₁ B₂ : Set α}
end IsBase
section dep_indep
variable {B B' I J D X : Set α} {e f : α}
end dep_indep
section copy
end copy
section IsBasis
variable {B I J X Y : Set α} {e : α}

theorem lhs_isBasis_iff_p :
    M.IsBasis I X ↔ (M.Indep I ∧ I ⊆ X ∧ ∀ ⦃J⦄, M.Indep J → I ⊆ J → J ⊆ X → I = J) ∧ X ⊆ M.E := by
  rw [IsBasis, maximal_subset_iff]
  tauto

end IsBasis
end Matroid
