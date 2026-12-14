import Init.Data.String.Lemmas.Pattern.Pred

namespace String.Slice.Pattern.Model.CharPred
namespace Decidable
end Decidable
end Pattern.Model.CharPred

theorem Pos.lhs_skipWhile_prop_eq_skipWhile_decide {p : Char → Prop} [DecidablePred p] {s : Slice}
    (curr : s.Pos) :
    Pos.skipWhile curr p = Pos.skipWhile curr (decide <| p ·) := by
  fun_induction Pos.skipWhile curr p with
  | case1 pos nextCurr h₁ h₂ ih =>
    conv => rhs; rw [Pos.skipWhile]
    simp [← Pos.skip?_prop_eq_skip?_decide, h₁, h₂, ih]
  | case2 pos nextCurr h ih =>
    conv => rhs; rw [Pos.skipWhile]
    simp [← Pos.skip?_prop_eq_skip?_decide, h, ih]
  | case3 pos h =>
    conv => rhs; rw [Pos.skipWhile]
    simp [← Pos.skip?_prop_eq_skip?_decide, h]

