import Mathlib.SetTheory.Cardinal.HasCardinalLT

universe w v u u'
namespace HasCardinalLT
section
variable {X : Type u} {κ : Cardinal.{v}} (h : HasCardinalLT X κ)
variable {Y : Type u'}
end
end HasCardinalLT

theorem lhs_hasCardinalLT_option_iff (X : Type u) (κ : Cardinal.{w})
    (hκ : Cardinal.aleph0 ≤ κ) :
    HasCardinalLT (Option X) κ ↔ HasCardinalLT X κ := by
  rw [hasCardinalLT_iff_of_equiv (Equiv.optionEquivSumPUnit.{0} X),
    hasCardinalLT_sum_iff _ _ _ hκ, and_iff_left_iff_imp]
  refine fun _ ↦ HasCardinalLT.of_le ?_ hκ
  rw [hasCardinalLT_aleph0_iff]
  infer_instance

