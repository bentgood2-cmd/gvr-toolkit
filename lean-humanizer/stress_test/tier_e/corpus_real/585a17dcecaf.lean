import Mathlib.Algebra.Prime.Lemmas

set_option doc.verso true
set_option doc.verso.suggestions false
variable {M N : Type*}
section Prime
variable [CommMonoidWithZero M]
section Map
variable [CommMonoidWithZero N] {F : Type*} {G : Type*} [FunLike F M N]
variable [MonoidWithZeroHomClass F M N] [FunLike G N M] [MulHomClass G N M]
variable (f : F) (g : G) {p : M}
end Map
variable {x y : M}

theorem lhs_prime_units_mul (u : Mˣ) : Prime (↑u * y) ↔ Prime y := by simp [Prime]

end Prime
