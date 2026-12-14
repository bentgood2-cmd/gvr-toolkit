import Mathlib.GroupTheory.GroupExtension.Defs

variable (N E G : Type*)
variable {N E G}
namespace AddGroupExtension
variable [AddGroup N] [AddGroup E] [AddGroup G] (S : AddGroupExtension N E G)
end AddGroupExtension
namespace GroupExtension
variable [Group N] [Group E] [Group G] (S : GroupExtension N E G)

theorem lhs_rightHom_inl (n : N) : S.rightHom (S.inl n) = 1 := by
  rw [← MonoidHom.mem_ker, ← S.range_inl_eq_ker_rightHom, MonoidHom.mem_range]
  exact exists_apply_eq_apply S.inl n

end GroupExtension
