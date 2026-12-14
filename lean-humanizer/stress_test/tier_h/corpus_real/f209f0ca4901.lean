import Mathlib.Algebra.GroupWithZero.ProdHom

namespace MonoidWithZeroHom
variable (G₀ H₀ : Type*) [GroupWithZero G₀] [GroupWithZero H₀]
variable {G₀ H₀}

theorem lhs_fst_inl [DecidablePred fun x : G₀ ↦ x = 0] (x : G₀) :
    fst _ H₀ (inl _ _ x) = x := by
  obtain rfl | ⟨_, rfl⟩ := GroupWithZero.eq_zero_or_unit x <;>
  simp [WithZero.withZeroUnitsEquiv, fst, inl]

end MonoidWithZeroHom
