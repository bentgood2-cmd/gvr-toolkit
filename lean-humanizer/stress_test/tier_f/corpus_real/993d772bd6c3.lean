import Mathlib.Algebra.TotalMonoidAlgebra.Defs

open Finset
variable {R M N O ι : Type*}
namespace TotalAddMonoidAlgebra
open Lean.PrettyPrinter Delaborator
end TotalAddMonoidAlgebra
namespace TotalMonoidAlgebra
section Notation
open Lean.PrettyPrinter Delaborator
end Notation
section Semiring
variable [Semiring R] {x y : R⟦M⟧} {r r₁ r₂ : R} {m m' m₁ m₂ m₁' m₂' : M}
section SMul
variable {A : Type*} [SMulZeroClass A R]
section
end
end SMul
section One
variable [One M]
end One
section Mul
variable [Mul M] [HasMulAntidiagonal M]

theorem lhs_coeff_mul (x y : R⟦M⟧) (m : M) : (x * y).coeff m =
    ∑ p ∈ mulAntidiagonal m, x.coeff p.1 * y.coeff p.2 := by simp [mul_def]

end Mul
end Semiring
end TotalMonoidAlgebra
