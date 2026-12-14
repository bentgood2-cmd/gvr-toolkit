theorem lt_trans' (a b c : Nat) (h1 : a < b) (h2 : b < c) : a < c := by
  calc a < b := h1
    _ < c := h2
