theorem or_false_elim (p : Prop) (h : p ∨ False) : p := by
  rcases h with hp | hf
  · exact hp
  · exact hf.elim
