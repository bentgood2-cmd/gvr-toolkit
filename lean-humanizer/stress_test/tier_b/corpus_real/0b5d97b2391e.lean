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

theorem IsBase.lhs_exchange_mem {e : α}
    (hB₁ : M.IsBase B₁) (hB₂ : M.IsBase B₂) (hxB₁ : e ∈ B₁) (hxB₂ : e ∉ B₂) :
    ∃ y, (y ∈ B₂ ∧ y ∉ B₁) ∧ M.IsBase (insert y (B₁ \ {e})) := by
  simpa using hB₁.exchange hB₂ ⟨hxB₁, hxB₂⟩

end IsBase
end Matroid
