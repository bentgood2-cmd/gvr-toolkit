import Mathlib.GroupTheory.GroupAction.ConjAct

variable (α M G : Type*)
namespace ConjAct
open MulAction Subgroup
variable {M G}
section DivInvMonoid
variable [DivInvMonoid G]
end DivInvMonoid
section Units
section Monoid
variable [Monoid M]
end Monoid
end Units
variable [Group G]

theorem lhs_coe_smul {G : Type*} [Group G] {H : Subgroup G} (g h : H) :
    (ConjAct.toConjAct g • h).1 = ConjAct.toConjAct g.1 • h.1 := by
  rfl

end ConjAct
