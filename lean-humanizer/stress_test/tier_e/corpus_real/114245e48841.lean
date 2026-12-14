import Mathlib.Analysis.Quaternion

open scoped RealInnerProductSpace
namespace Quaternion
section infinite_sum
variable {α : Type*} {L : SummationFilter α}

theorem lhs_summable_coe {f : α → ℝ} : (Summable (fun a => (f a : ℍ)) L) ↔ Summable f L := by
  simpa only using!
    Summable.map_iff_of_leftInverse (algebraMap ℝ ℍ) (show ℍ →ₗ[ℝ] ℝ from
      QuaternionAlgebra.reₗ _ _ _)
      (continuous_algebraMap _ _) continuous_re re_coe

end infinite_sum
end Quaternion
