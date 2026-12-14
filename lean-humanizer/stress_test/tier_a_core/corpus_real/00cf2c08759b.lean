import Std.Data.DTreeMap.Internal.WF.Lemmas

set_option autoImplicit false
set_option linter.all true
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {δ : Type w}
namespace Std.DTreeMap.Internal.Impl
open Std.Internal
open Std.Internal.List

theorem lhs_getKey_qₘ_eq_getKey_q [Ord α] [TransOrd α] [BEq α] [LawfulBEqOrd α] {k : α} {t : Impl α β}
    (hto : t.Ordered) : t.getKey?ₘ k = List.getKey? k t.toListModel := by
  rw [getKey?ₘ, applyCell_eq_apply_toListModel hto (fun l _ => List.getKey? k l)]
  · rintro ⟨(_|p), hp⟩ -
    · simp [Cell.getKey?]
    · simp only [Cell.getKey?, Option.toList_some, List.getKey?,
        ]
      simp [BEq.symm <| compare_eq_iff_beq.mp (hp p rfl)]
  · exact fun l₁ l₂ h => List.getKey?_of_perm
  · exact fun l₁ l₂ h => List.getKey?_append_of_containsKey_eq_false

end Std.DTreeMap.Internal.Impl
