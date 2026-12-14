import Init.Data.String.Decode


theorem Char.lhs_toNat_le {c : Char} : c.toNat ≤ 0x10ffff := by
  have := c.valid
  simp [UInt32.isValidChar, Nat.isValidChar] at this
  omega

