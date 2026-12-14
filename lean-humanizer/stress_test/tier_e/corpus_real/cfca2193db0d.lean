import Mathlib.GroupTheory.SpecificGroups.Cyclic

variable {α G G' : Type*} {a : α}
section Cyclic
open Subgroup
variable [Group α] [Group G] [Group G']
open Finset Nat
section Totient
variable [DecidableEq α] [Fintype α] (hn : ∀ n : ℕ, 0 < n → #{a : α | a ^ n = 1} ≤ n)
open Nat
end Totient
end Cyclic
section QuotientCenter
open Subgroup
variable [Group G] [Group G']
end QuotientCenter
namespace IsSimpleGroup
section CommSimpleGroup
variable [CommGroup α] [IsSimpleGroup α]
end CommSimpleGroup
end IsSimpleGroup
section SpecificInstances
end SpecificInstances
section EquivInt
end EquivInt
section Exponent
open Monoid
end Exponent
section ZMod
open Subgroup AddSubgroup
section addGenerator
variable [AddGroup G] {g : G} (hg : ∀ x, x ∈ zmultiples g) {n : ℕ} (hn : Nat.card G = n)

theorem lhs_zmodAddEquivOfGenerator_apply_one : zmodAddEquivOfGenerator hg hn 1 = g := by
  simpa using zmodAddEquivOfGenerator_apply_intCast hg hn 1

end addGenerator
end ZMod
