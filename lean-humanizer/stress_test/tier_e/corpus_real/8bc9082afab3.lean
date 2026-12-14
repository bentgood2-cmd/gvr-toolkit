import Mathlib.NumberTheory.NumberField.Cyclotomic.Basic

universe u
open Algebra IsCyclotomicExtension Polynomial NumberField
open scoped Cyclotomic Nat
variable {p k n : ℕ} {K : Type u} [Field K] {ζ : K} [hp : Fact p.Prime]
namespace IsCyclotomicExtension.Rat
variable [CharZero K]
end IsCyclotomicExtension.Rat
section PowerBasis
open IsCyclotomicExtension.Rat
namespace IsPrimitiveRoot
section CharZero
variable [CharZero K]
end CharZero
variable [CharZero K]

theorem lhs_finite_quotient_span_sub_one_p [hcycl : IsCyclotomicExtension {p} ℚ K]
    (hζ : IsPrimitiveRoot ζ p) :
    Finite (𝓞 K ⧸ Ideal.span {hζ.toInteger - 1}) := by
  have : IsCyclotomicExtension {p ^ (0 + 1)} ℚ K := by simpa using hcycl
  replace hζ : IsPrimitiveRoot ζ (p ^ (0 + 1)) := by simpa using hζ
  exact hζ.finite_quotient_span_sub_one

end IsPrimitiveRoot
end PowerBasis
