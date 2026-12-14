import Mathlib.LinearAlgebra.LinearIndependent.Defs

noncomputable section
open Function Module Set Submodule
universe u' u
variable {ι : Type u'} {ι' : Type*} {R : Type*} {K : Type*} {s : Set ι}
variable {M : Type*} {M' : Type*} {V : Type u}
section Semiring
variable {v : ι → M}
variable [Semiring R] [AddCommMonoid M] [AddCommMonoid M']
variable [Module R M] [Module R M']
variable (R) (v)
variable {R v}
section Indexed
end Indexed
section repr
variable (hv : LinearIndependent R v) {i : ι}
variable [Nontrivial R]
end repr
section Maximal
universe v w
end Maximal
section LinearlyCanonicallyOrdered
variable [LinearOrder R] [CanonicallyOrderedAdd R] [AddRightReflectLE R] [IsCancelAdd M]

theorem Fintype.lhs_not_linearIndependent_iffₒₛ [DecidableEq ι] [Fintype ι] :
    ¬ LinearIndependent R v ↔ ∃ t, ∃ (f : ι → R),
      ∑ i ∈ t, f i • v i = ∑ i ∉ t, f i • v i ∧ ∃ i ∈ t, 0 < f i := by
  simp only [linearIndependent_iffₒₛ, not_forall, pos_iff_ne_zero]
  refine ⟨fun ⟨t, f, heq, i, hfi⟩ => ?_, fun ⟨t, f, heq, i, hi, hfi⟩ =>
    ⟨t, f, heq, i, hfi⟩⟩
  by_cases hi' : i ∈ t
  · exact ⟨t, f, heq, i, hi', hfi⟩
  · refine ⟨tᶜ, f, ?_, i, Finset.mem_compl.2 hi', hfi⟩
    simp [heq]

end LinearlyCanonicallyOrdered
end Semiring
end
