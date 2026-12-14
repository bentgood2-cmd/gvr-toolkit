import Mathlib.Combinatorics.SimpleGraph.IncMatrix

open Finset Matrix SimpleGraph Sym2
namespace SimpleGraph
variable (R : Type*) {α : Type*} (G : SimpleGraph α)
variable {R}
section MulZeroOneClass
variable [MulZeroOneClass R] [DecidableEq α] [DecidableRel G.Adj] {a b : α} {e : Sym2 α}
variable [Nontrivial R]
end MulZeroOneClass
section NonAssocSemiring
variable [NonAssocSemiring R] [DecidableEq α] [DecidableRel G.Adj] {a : α} {e : Sym2 α}

theorem lhs_sum_incMatrix_apply [Fintype (Sym2 α)] [Fintype (neighborSet G a)] :
    ∑ e, G.incMatrix R a e = G.degree a := by
  simp [incMatrix_apply', sum_boole, Set.filter_mem_univ_eq_toFinset, card_incidenceSet_eq_degree,
    -Set.fintypeCard_eq_ncard]

end NonAssocSemiring
end SimpleGraph
