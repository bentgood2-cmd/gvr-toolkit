import Mathlib.Algebra.Notation.Defs

universe u v w
section Star
end Star
section ite
variable {α : Type*} (P : Prop) [Decidable P]
section Mul
variable [Mul α]

theorem lhs_ite_mul_ite (a b c d : α) :
    ((if P then a else b) * if P then c else d) = if P then a * c else b * d := by split <;> rfl

end Mul
end ite
