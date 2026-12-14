import Mathlib.FieldTheory.PolynomialGaloisGroup

noncomputable section
open scoped Polynomial
open Module
namespace Polynomial
variable {F : Type*} [Field F] (p q : F[X])
  (E E' : Type*) [Field E] [Field E'] [Algebra F E] [Algebra F E']
namespace Gal
section RootsAction
variable {p E}
variable (p E)
end RootsAction
variable {p q}
variable (p q)

theorem lhs_mul_splits_in_splittingField_of_mul {p₁ q₁ p₂ q₂ : F[X]} (hq₁ : q₁ ≠ 0) (hq₂ : q₂ ≠ 0)
    (h₁ : (p₁.map (algebraMap F q₁.SplittingField)).Splits)
    (h₂ : (p₂.map (algebraMap F q₂.SplittingField)).Splits) :
    ((p₁ * p₂).map (algebraMap F (q₁ * q₂).SplittingField)).Splits := by
  rw [Polynomial.map_mul]
  apply Splits.mul
  · rw [←
      (SplittingField.lift q₁
          ((SplittingField.splits _).of_dvd (map_ne_zero (mul_ne_zero hq₁ hq₂))
             ((map_dvd_map' _).mpr (dvd_mul_right q₁ q₂)))).comp_algebraMap, ← map_map]
    exact h₁.map _
  · rw [←
      (SplittingField.lift q₂
          ((SplittingField.splits _).of_dvd (map_ne_zero (mul_ne_zero hq₁ hq₂))
             ((map_dvd_map' _).mpr (dvd_mul_left q₂ q₁)))).comp_algebraMap, ← map_map]
    exact h₂.map _

end Gal
end Polynomial
end
