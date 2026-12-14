import Mathlib.Data.Bool.Count

set_option doc.verso true
set_option doc.verso.suggestions false
namespace List
namespace IsChain
variable {l : List Bool}

theorem lhs_count_not_eq_count (hl : IsChain (· ≠ ·) l) (h2 : Even (length l)) (b : Bool) :
    count (!b) l = count b l := by
  rcases l with - | ⟨x, l⟩
  · rfl
  grind [count_cons_of_ne x.not_ne_self.symm, hl.count_not_cons]

end IsChain
end List
