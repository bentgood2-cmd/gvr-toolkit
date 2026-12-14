import Mathlib.Combinatorics.SimpleGraph.Cayley

namespace SimpleGraph
variable {M : Type*} (s : Set M)
section Mul
variable [Mul M]
end Mul
section Semigroup
variable [Semigroup M]
end Semigroup
section MulOneClass
variable [MulOneClass M]
end MulOneClass
section Group
variable [Group M]

theorem lhs_mulCayley_univ : mulCayley (Set.univ : Set M) = ⊤ := by
  ext _ _
  simp [mulCayley_adj]

end Group
end SimpleGraph
