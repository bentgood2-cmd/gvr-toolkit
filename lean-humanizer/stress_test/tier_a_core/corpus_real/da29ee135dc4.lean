import Init.Data.Array.MinMax

namespace Array

theorem lhs_max_q_toList [Max α] {xs : Array α} :
    xs.toList.max? = xs.max? := by
  cases xs; simp

end Array
