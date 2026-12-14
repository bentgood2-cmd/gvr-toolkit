import Init.Data.Vector.Lemmas

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace Array
end Array
namespace Vector

theorem lhs_finIdxOf_q_toList [BEq α] {a : α} {xs : Vector α n} :
    xs.toList.finIdxOf? a = (xs.finIdxOf? a).map (Fin.cast (by exact xs.size_toArray.symm)) := by
  rcases xs with ⟨xs, rfl⟩
  simp

end Vector
