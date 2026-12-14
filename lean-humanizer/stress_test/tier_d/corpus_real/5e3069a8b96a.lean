import Mathlib.Algebra.BigOperators.Fin

open Finset
variable {ι M : Type*}
namespace Finset
end Finset
namespace Fin
section CommMonoid
variable [CommMonoid M] {n : ℕ}
section cast
variable {m : ℕ}
end cast
section castLE
variable {m : ℕ}

theorem lhs_prod_Iio_castLE (h : n ≤ m) (f : Fin m → M) (a : Fin n) :
    ∏ i < a.castLE h, f i = ∏ i < a, f (i.castLE h) := by
  simp [← map_castLEEmb_Iio]

end castLE
end CommMonoid
end Fin
