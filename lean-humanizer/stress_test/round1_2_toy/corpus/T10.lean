theorem cases_bool (b : Bool) : b = true ∨ b = false := by
  cases b
  case false => exact Or.inr rfl
  case true => exact Or.inl rfl
