import Mathlib.Algebra.Group.Subgroup.ZPowers.Lemmas

variable {G : Type*} [Group G]
variable {A : Type*} [AddGroup A]
variable {N : Type*} [Group N]
namespace Subgroup
end Subgroup
namespace AddSubgroup
section IsAddTorsionFree
variable [IsAddTorsionFree A] {a : A}

theorem lhs_coe_zmultiplesEquivInt_symm_apply (ha : a ≠ 0) (n : ℤ) :
    ((zmultiplesEquivInt ha).symm n : A) = n • a := by
  simp only [zmultiplesEquivInt, AddEquiv.symm_symm, AddEquiv.trans_apply,
    AddEquiv.addSubgroupCongr_apply, AddMonoidHom.ofInjective_apply, zmultiplesHom_apply]

end IsAddTorsionFree
end AddSubgroup
