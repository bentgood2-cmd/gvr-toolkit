import Mathlib.NumberTheory.PythagoreanTriples

noncomputable section
namespace PythagoreanTriple
variable {x y z : ℤ}
variable (h : PythagoreanTriple x y z)
end PythagoreanTriple
section circleEquivGen
variable {K : Type*} [Field K]
end circleEquivGen
namespace PythagoreanTriple
variable {x y z : ℤ} (h : PythagoreanTriple x y z)

theorem lhs_classified : h.IsClassified := by
  by_cases h0 : Int.gcd x y = 0
  · obtain ⟨hx, hy⟩ := Int.gcd_eq_zero_iff.mp h0
    use 0, 1, 0
    simp [hx, hy]
  apply h.isClassified_of_normalize_isPrimitiveClassified
  apply h.normalize.isPrimitiveClassified_of_coprime
  apply Int.gcd_div_gcd_div_gcd (Nat.pos_of_ne_zero h0)

end PythagoreanTriple
end
