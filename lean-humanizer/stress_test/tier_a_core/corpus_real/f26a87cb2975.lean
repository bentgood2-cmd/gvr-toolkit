import Init.Omega.IntList

namespace List

theorem lhs_getElem_q_zipWithAll {f : Option α → Option β → γ} {i : Nat} :
    (zipWithAll f as bs)[i]? = match as[i]?, bs[i]? with
      | none, none => .none | a?, b? => some (f a? b?) := by
  induction as generalizing bs i with
  | nil => induction bs generalizing i with
    | nil => simp
    | cons b bs bih => cases i <;> simp_all [getElem?_cons_succ]
  | cons a as aih => cases bs with
    | nil =>
      specialize @aih []
      cases i <;> simp_all [getElem?_cons_succ]
    | cons b bs => cases i <;> simp_all [getElem?_cons_succ]

end List
