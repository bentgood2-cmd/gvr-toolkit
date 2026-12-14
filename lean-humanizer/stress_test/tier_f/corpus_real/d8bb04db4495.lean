import Mathlib.LinearAlgebra.Dimension.Finite

noncomputable section
universe u v v' w
variable {R : Type u} {M : Type v} {ι : Type w}
variable [Semiring R] [AddCommMonoid M]
variable [Module R M]
open Cardinal Function Module Set Submodule
section RankZero
variable {R M : Type*} [Ring R] [AddCommGroup M] [Module R M]
section
variable [IsDomain R] [IsTorsionFree R M]
end
end RankZero
section Finite

theorem Module.lhs_finite_of_rank_eq_nat [Module.Free R M] {n : ℕ} (h : Module.rank R M = n) :
    Module.Finite R M := by
  nontriviality R
  obtain ⟨⟨ι, b⟩⟩ := Module.Free.exists_basis (R := R) (M := M)
  have := mk_lt_aleph0_iff.mp <|
    b.linearIndependent.cardinal_le_rank |>.trans_eq h |>.trans_lt natCast_lt_aleph0
  exact Module.Finite.of_basis b

end Finite
end
