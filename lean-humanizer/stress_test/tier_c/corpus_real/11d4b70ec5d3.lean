import Mathlib.Data.DFinsupp.Defs

universe u u₁ u₂ v v₁ v₂ v₃ w x y l
variable {ι : Type u} {β : ι → Type v} {β₁ : ι → Type v₁} {β₂ : ι → Type v₂}
namespace DFinsupp
section Basic
variable [∀ i, Zero (β i)] [∀ i, Zero (β₁ i)] [∀ i, Zero (β₂ i)]
section Piecewise
variable (x y : Π₀ i, β i) (s : Set ι) [∀ i, Decidable (i ∈ s)]
end Piecewise
end Basic
section Algebra
end Algebra
section FilterAndSubtypeDomain
variable (γ β)
variable {γ β}
variable (γ β)
variable {γ β}
end FilterAndSubtypeDomain
section Basic
variable [∀ i, Zero (β i)]
section DecidableEq
variable [DecidableEq ι]
variable {s : Finset ι} {x : ∀ i : (↑s : Set ι), β i} {i : ι}
end DecidableEq
variable [DecidableEq ι]
section SingleAndZipWith
variable [∀ i, Zero (β₁ i)] [∀ i, Zero (β₂ i)]
end SingleAndZipWith
section Update
variable (f : Π₀ i, β i) (i) (b : β i)
variable (j : ι)
end Update
end Basic
section DecidableEq
variable [DecidableEq ι]
section AddMonoid
variable [∀ i, AddZeroClass (β i)]
variable (β)
variable {β}
end AddMonoid
section SupportBasic
variable [∀ i, Zero (β i)] [∀ (i) (x : β i), Decidable (x ≠ 0)]
section MapRangeAndZipWith
variable [∀ i, Zero (β₁ i)] [∀ i, Zero (β₂ i)]
variable [∀ (i) (x : β₁ i), Decidable (x ≠ 0)] [∀ (i) (x : β₂ i), Decidable (x ≠ 0)]
end MapRangeAndZipWith
section FilterAndSubtypeDomain
variable {p : ι → Prop} [DecidablePred p]
end FilterAndSubtypeDomain
end SupportBasic
end DecidableEq
section Equiv
open Finset
variable {κ : Type*}
variable {α : Option ι → Type v}

theorem lhs_extendWith_zero [DecidableEq ι] [∀ i, Zero (α i)] (x : α none) :
    (0 : Π₀ i, α (some i)).extendWith x = single none x := by
  ext (_ | j)
  · rw [extendWith_none, single_eq_same]
  · rw [extendWith_some, single_eq_of_ne (Option.some_ne_none _), zero_apply]

end Equiv
end DFinsupp
