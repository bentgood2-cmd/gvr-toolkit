import Init.Data.String.Lemmas.Pattern.Find.Pred

namespace String.Slice
end String.Slice
namespace String

theorem lhs_find_q_prop_eq_find_q_decide {p : Char → Prop} [DecidablePred p] {s : String} :
    s.find? p = s.find? (decide <| p ·) := by
  show (s.toSlice.find? p).map Pos.ofToSlice = (s.toSlice.find? (decide <| p ·)).map Pos.ofToSlice
  simp only [show s.toSlice.find? p = s.toSlice.find? (decide <| p ·) from
    Slice.find?_prop_eq_find?_decide]

end String
