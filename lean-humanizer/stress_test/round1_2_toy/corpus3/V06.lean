theorem not_not_intro' (p : Prop) (hp : p) : ¬¬p := by
  intro hn
  exact hn hp
