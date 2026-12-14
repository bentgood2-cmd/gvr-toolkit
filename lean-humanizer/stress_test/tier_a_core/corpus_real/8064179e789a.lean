import Init.Data.String.Defs

namespace String

theorem Pos.Raw.lhs_offsetBy_rawEndPos_left {p : Pos.Raw} {s : String} :
    s.rawEndPos.offsetBy p = p + s := by
  simp [Pos.Raw.ext_iff]

end String
