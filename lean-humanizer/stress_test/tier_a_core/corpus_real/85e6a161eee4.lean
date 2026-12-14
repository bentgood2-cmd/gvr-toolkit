import Init.Control.Lawful.Basic

open Function

theorem lhs_pure_id_seq [Applicative f] [LawfulApplicative f] (x : f α) : pure id <*> x = x := by
  simp [pure_seq]

