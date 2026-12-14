import Mathlib.Data.ZMod.Basic

open Function ZMod
namespace ZMod
section UniversalProperty
variable {n : ℕ} {R : Type*}
section
variable [AddGroupWithOne R]
variable {S : Type*} [AddGroupWithOne S]
end
variable (R) [Ring R]
variable {R}
section CharDvd
variable {m : ℕ} [CharP R m]
end CharDvd
section CharEq
variable [CharP R n]
variable (R)
end CharEq
end UniversalProperty
variable {m n : ℕ}

theorem lhs_ker_intCastAddHom (n : ℕ) :
    (Int.castAddHom (ZMod n)).ker = AddSubgroup.zmultiples (n : ℤ) := by
  ext
  rw [Int.mem_zmultiples_iff, AddMonoidHom.mem_ker, Int.coe_castAddHom,
    intCast_zmod_eq_zero_iff_dvd]

end ZMod
