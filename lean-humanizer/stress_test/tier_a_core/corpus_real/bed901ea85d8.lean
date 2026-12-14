import Init.Data.List.MinMaxIdx

open Std
open scoped OppositeOrderInstances
set_option doc.verso true
set_option linter.missingDocs true
set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace List
section Append
end Append

theorem lhs_maxIdxOn_q_cons_eq_some_maxIdxOn
    [LE β] [DecidableLE β] {f : α → β} {x : α} {xs : List α} :
    (x :: xs).maxIdxOn? f = some ((x :: xs).maxIdxOn f (nomatch ·)) := by
  letI : LE β := LE.opposite inferInstance
  exact List.minIdxOn?_cons_eq_some_minIdxOn

end List
