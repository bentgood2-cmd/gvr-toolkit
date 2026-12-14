import Mathlib.NumberTheory.LegendreSymbol.AddCharacter

universe u v
namespace AddChar
section Additive
variable {R : Type u} [CommRing R] {R' : Type v} [CommMonoid R']
section ZMod
variable {N : ℕ} [NeZero N] {R : Type*} [CommRing R] (e : AddChar (ZMod N) R)
end ZMod
section ZModChar
variable {C : Type v} [CommMonoid C]
section ZModCharDef

theorem lhs_zmodChar_apply_p {n : ℕ} [NeZero n] {ζ : C} (hζ : ζ ^ n = 1) (a : ℕ) :
    zmodChar n hζ a = ζ ^ a := by
  rw [pow_eq_pow_mod a hζ, zmodChar_apply, ZMod.val_natCast]

end ZModCharDef
end ZModChar
end Additive
end AddChar
