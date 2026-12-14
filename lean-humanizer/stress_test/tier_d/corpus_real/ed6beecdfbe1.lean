import Mathlib.NumberTheory.NumberField.Discriminant.Basic

namespace NumberField
open Module NumberField NumberField.InfinitePlace
open Matrix hiding zpow_neg_one zpow_mul
open scoped Real nonZeroDivisors
variable (K : Type*) [Field K] [NumberField K]
open MeasureTheory MeasureTheory.Measure ZSpan NumberField.mixedEmbedding
  NumberField.InfinitePlace ENNReal NNReal Complex
section rootDiscr
end rootDiscr
variable {K}
namespace hermiteTheorem
open Polynomial
open scoped IntermediateField
variable (A : Type*) [Field A] [CharZero A]

theorem lhs_finite_of_finite_generating_set {p : IntermediateField ℚ A → Prop}
    (S : Set {F : IntermediateField ℚ A // p F}) {T : Set A}
    (hT : T.Finite) (h : ∀ F ∈ S, ∃ x ∈ T, F = ℚ⟮x⟯) :
    S.Finite := by
  rw [← Set.finite_coe_iff] at hT
  refine Set.finite_coe_iff.mp <| Finite.of_injective
    (fun ⟨F, hF⟩ ↦ (⟨(h F hF).choose, (h F hF).choose_spec.1⟩ : T)) (fun _ _ h_eq ↦ ?_)
  rw [Subtype.ext_iff, Subtype.ext_iff]
  convert congr(ℚ⟮$(Subtype.mk_eq_mk.mp h_eq)⟯)
  all_goals exact (h _ (Subtype.mem _)).choose_spec.2

end hermiteTheorem
end NumberField
