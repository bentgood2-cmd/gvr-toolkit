theorem dne_or (p : Prop) (q : Prop) (hq : q) : p ∨ ¬p ∨ q := by
  by_cases hp : p
  · exact Or.inl hp
  · exact Or.inr (Or.inl hp)
