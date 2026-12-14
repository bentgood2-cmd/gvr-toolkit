import Mathlib.Algebra.Module.Presentation.Basic

universe w' w'' w₀ w₁ v'' v' v u
namespace Module
variable (A : Type u) [Ring A]
namespace Relations
variable {A} (relations : Relations.{w₀, w₁} A)
variable (M : Type v) [AddCommGroup M] [Module A M]
namespace Solution
variable {relations M}
section
variable (solution : relations.Solution M)
variable {N : Type v'} [AddCommGroup N] [Module A N] (f : M →ₗ[A] N)
variable {solution}
end
section
variable (π : (relations.G →₀ A) →ₗ[A] M) (hπ : ∀ (r : relations.R), π (relations.relation r) = 0)
end
section
variable (π : (relations.G →₀ A) →ₗ[A] M) (hπ : π.comp relations.map = 0)
end
section
variable (solution : relations.Solution M)
end
namespace IsPresentation
variable {solution : relations.Solution M} (h : solution.IsPresentation)
variable {N : Type v'} [AddCommGroup N] [Module A N]

theorem lhs_postcomp_desc (s : relations.Solution N) :
    solution.postcomp (h.desc s) = s := by aesop

end IsPresentation
end Solution
end Relations
end Module
